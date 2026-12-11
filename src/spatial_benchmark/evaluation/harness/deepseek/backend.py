"""Run DeepSeek Harness ACP sessions on the benchmark Responses route."""

import asyncio
import base64
import os
import signal
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Self

from PIL import Image
from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.evaluation.harness.cursor.acp import ACP, CursorError
from spatial_benchmark.evaluation.harness.opencode import mcp_bridge
from spatial_benchmark.evaluation.harness.responses import relay
from spatial_benchmark.evaluation.harness.session import (
    Event,
    HarnessError,
    RouteUnavailable,
    Turn,
)
from spatial_benchmark.evaluation.harness.tools import PythonTool, tool_socket
from spatial_benchmark.paths import SOURCE_ROOT

PROVIDER = "benchmark-responses"
KEY = "BENCHMARK_PLAN_RELAY_KEY"
VERSION = "0.2.3-alpha.3"
ACP_INLINE_LIMIT = 3 * 1024**2
DISABLED = (
    "session-log-deepseek",
    "plugin-package-inventory-deepseek",
    "tool-web",
    "web-search-deepseek",
    "web-deepseek-api",
    "web-fetch-http",
    "session-telemetry-otel",
    "otel",
    "remote-access",
    "tool-bash",
    "tool-pwsh",
    "tool-jobs",
    "tool-fs",
    "tool-fs-search",
    "agent-instructions",
    "tool-skill",
    "upstream-skills",
    "tool-agent-team",
    "tool-subagent-control",
    "tool-subagent",
    "tool-subagent-fork",
    "tool-workflow",
    "tool-goal",
    "tool-plugin-manager",
)


def image_block(path: Path) -> Event:
    """Preserve original pixels when ACP cannot admit the PNG encoding."""
    original = path.read_bytes()
    if len(original) <= ACP_INLINE_LIMIT:
        return {
            "type": "image",
            "mimeType": "image/png",
            "data": base64.b64encode(original).decode(),
        }

    packed = BytesIO()
    with Image.open(BytesIO(original)) as image:
        image.save(packed, format="WEBP", lossless=True, exact=True)
        with Image.open(packed) as decoded:
            if (
                image.size != decoded.size
                or image.convert("RGBA").tobytes() != decoded.convert("RGBA").tobytes()
            ):
                raise HarnessError("The ACP transport cannot preserve this image.")
    if packed.getbuffer().nbytes > ACP_INLINE_LIMIT:
        raise HarnessError("The lossless ACP transport exceeds the inline limit.")
    return {
        "type": "image",
        "mimeType": "image/webp",
        "data": base64.b64encode(packed.getbuffer()).decode(),
    }


@dataclass(frozen=True)
class Provider:
    agent: Path
    plan: relay.Plan


def profile(local: relay.Relay) -> list[Event]:
    return [
        *({"id": name, "disabled": True} for name in DISABLED),
        {"id": "acp", "config": {"provider": PROVIDER, "model": relay.MODEL}},
        {
            "id": "llm-pi-ai",
            "config": {
                "providers": {
                    PROVIDER: {
                        "apiKeyEnv": KEY,
                        "api": "openai-responses",
                        "baseURL": local.address,
                        "reasoning": relay.EFFORT,
                        "models": [
                            {
                                "id": relay.MODEL,
                                "name": relay.MODEL,
                                "input": ["text", "image"],
                                "reasoningEfforts": {relay.EFFORT: relay.EFFORT},
                                "contextWindow": relay.CONTEXT,
                                "maxTokens": relay.OUTPUT,
                            }
                        ],
                    }
                }
            },
        },
    ]


class DeepSeekSession:
    def __init__(self: Self, acp: ACP, session_id: str, local: relay.Relay) -> None:
        self.acp = acp
        self.id = session_id
        self.local = local
        self.turns: dict[str, asyncio.Task[Turn]] = {}

    async def start(self: Self, prompt: str, images: list[Path]) -> str:
        if not images:
            self.local.allow_tool = False
        blocks = [{"type": "text", "text": prompt}]
        for position, image in enumerate(images, start=1):
            blocks.append({"type": "text", "text": f"Image {position}"})
            blocks.append(image_block(image))
        turn = str(len(self.turns) + 1)
        self.turns[turn] = asyncio.create_task(self.prompt(blocks))
        return turn

    async def prompt(self: Self, blocks: list[Event]) -> Turn:
        start = len(self.acp.answer)
        first_event = len(self.local.events)
        try:
            result = await self.acp.request(
                "session/prompt", {"sessionId": self.id, "prompt": blocks}
            )
        except CursorError as error:
            self.check_route(first_event)
            raise HarnessError(
                "DeepSeek Harness rejected the prompt. See the ACP receipt."
            ) from error
        self.check_route(first_event)
        events = self.local.events[first_event:]
        usage = {
            "model_calls": len(events),
            "tokens": [event["usage"] for event in events if event.get("usage")]
            or None,
        }
        reason = result.get("stopReason")
        statuses = {"end_turn": "completed", "cancelled": "interrupted"}
        return Turn(
            "".join(self.acp.answer[start:]),
            statuses.get(reason, "failed"),
            usage,
            None if reason in statuses else str(reason),
        )

    def check_route(self: Self, first_event: int) -> None:
        blocked = {401, 403, 429, "unapproved_function"}
        if any(event["status"] in blocked for event in self.local.events[first_event:]):
            raise RouteUnavailable(
                "The DeepSeek Harness subscription route was blocked."
            )

    async def wait(self: Self, turn: str) -> Turn:
        return await asyncio.shield(self.turns[turn])

    async def interrupt(self: Self, turn: str) -> None:
        if not self.turns[turn].done():
            await self.acp.send(
                {"method": "session/cancel", "params": {"sessionId": self.id}}
            )

    async def close(self: Self) -> None:
        for task in self.turns.values():
            if not task.done():
                task.cancel()
        await asyncio.gather(*self.turns.values(), return_exceptions=True)


async def initialize(acp: ACP, workspace: Path, socket: Path) -> str:
    hello = await acp.request(
        "initialize", {"protocolVersion": 1, "clientCapabilities": {}}
    )
    if not hello["agentCapabilities"]["promptCapabilities"].get("image"):
        raise RouteUnavailable("DeepSeek Harness ACP does not accept image prompts.")
    created = await acp.request(
        "session/new",
        {
            "cwd": str(workspace),
            "mcpServers": [
                {
                    "name": "benchmark",
                    "command": sys.executable,
                    "args": ["-m", mcp_bridge.__name__, str(socket), "case"],
                    "env": [
                        {
                            "name": "PYTHONPATH",
                            "value": str(SOURCE_ROOT),
                        }
                    ],
                }
            ],
        },
    )
    session_id = created["sessionId"]
    effort = next(
        (
            option
            for option in created.get("configOptions", [])
            if option["id"] == "reasoning_effort"
        ),
        None,
    )
    if not effort:
        raise RouteUnavailable(
            "DeepSeek Harness ACP did not advertise reasoning effort."
        )
    if effort["currentValue"] != relay.EFFORT:
        await acp.request(
            "session/set_config_option",
            {
                "sessionId": session_id,
                "configId": effort["id"],
                "value": relay.EFFORT,
            },
        )
    return session_id


@asynccontextmanager
async def session(
    provider: Provider, workspace: Path, tool: PythonTool, receipts: Path
) -> AsyncIterator[DeepSeekSession]:
    runtime = workspace.parent
    home = runtime / "dsh"
    home.mkdir()
    socket = runtime / "mcp.sock"
    patch = home / "profile.json"
    async with relay.serve(provider.plan) as local, tool_socket({"case": tool}, socket):
        write_json(patch, profile(local))
        env = {
            key: value
            for key, value in os.environ.items()
            if key in {"PATH", "LANG", "LC_ALL"}
        } | {
            "HOME": str(home),
            "DSH_HOME": str(home),
            "XDG_CONFIG_HOME": str(home / "config"),
            "XDG_STATE_HOME": str(home / "state"),
            "XDG_CACHE_HOME": str(home / "cache"),
            "XDG_DATA_HOME": str(home / "data"),
            KEY: local.key,
        }
        with (
            (receipts / "acp.jsonl").open("w") as events,
            (receipts / "deepseek.stderr.log").open("wb") as stderr,
        ):
            process = await asyncio.create_subprocess_exec(
                str(provider.agent),
                "--profile",
                "acp",
                "--patch",
                str(patch),
                cwd=workspace,
                env=env,
                start_new_session=True,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=stderr,
                limit=32 * 1024**2,
            )
            session = None
            try:
                acp = ACP(process, events)
                async with asyncio.timeout(20):
                    session = DeepSeekSession(
                        acp, await initialize(acp, workspace, socket), local
                    )
                yield session
            except (CursorError, KeyError) as error:
                raise HarnessError(
                    "Could not initialize DeepSeek Harness ACP. See the ACP receipt."
                ) from error
            finally:
                if session:
                    await session.close()
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGTERM)
                try:
                    await asyncio.wait_for(process.wait(), 5)
                except TimeoutError:
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)
                    await process.wait()
                write_json(receipts / "responses-usage.json", local.events)
