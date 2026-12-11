"""Drive OpenCode v2 against a pinned inference route."""

import asyncio
import base64
import json
import os
import signal
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Self
from urllib.parse import urlsplit

import httpx
from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.evaluation.direct.vllm import QWEN
from spatial_benchmark.evaluation.harness.opencode import ark, vllm
from spatial_benchmark.evaluation.harness.responses import relay
from spatial_benchmark.evaluation.harness.session import (
    Event,
    HarnessError,
    RouteUnavailable,
    Turn,
)
from spatial_benchmark.evaluation.harness.tools import PythonTool, tool_socket
from spatial_benchmark.paths import SOURCE_ROOT

PROVIDER = "benchmark-vllm"
RESPONSES = "benchmark-responses"
EXPLORE = "benchmark"
FINAL = "benchmark-final"
MODEL = {"providerID": PROVIDER, "id": QWEN}
TOOL = "benchmark_run_python"
DENY_ALL = {"action": "*", "resource": "*", "effect": "deny"}
ALLOW_PYTHON = {"action": TOOL, "resource": "*", "effect": "allow"}
VERSION = "2.4.3"


def local_endpoint(url: str) -> str:
    value = urlsplit(url)
    if (
        value.scheme != "http"
        or value.hostname != "127.0.0.1"
        or not value.port
        or value.netloc != f"127.0.0.1:{value.port}"
        or value.path.rstrip("/") != "/v1"
        or value.query
        or value.fragment
    ):
        raise ValueError("vLLM endpoints must be http://127.0.0.1:PORT/v1.")
    return url.rstrip("/")


def config(
    endpoint: str,
    socket: Path,
    exploration_seconds: float = 900,
    *,
    ark_model: str = ark.MODEL,
    vllm_model: str = QWEN,
    plan_relay: relay.Relay | None = None,
) -> Event:
    if plan_relay is not None:
        provider_id, model = RESPONSES, relay.MODEL
        provider = {
            "package": "@opencode/ai/providers/openai-compatible/responses",
            "env": ["BENCHMARK_PLAN_RELAY_KEY"],
            "settings": {
                "baseURL": plan_relay.address,
                "apiKey": "{env:BENCHMARK_PLAN_RELAY_KEY}",
            },
            "body": {"reasoning": {"effort": relay.EFFORT}, "store": False},
            "models": {
                model: {
                    "name": model,
                    "limit": {"context": relay.CONTEXT, "output": relay.OUTPUT},
                    "capabilities": {
                        "input": ["text", "image"],
                        "output": ["text"],
                        "tools": True,
                        "reasoning": {"supported": True},
                    },
                }
            },
        }
    elif endpoint == ark.BASE_URL:
        provider_id, model = ark.PROVIDER, ark_model
        provider = ark.provider(model)
    else:
        provider_id, model = PROVIDER, vllm_model
        provider = vllm.provider(endpoint, model)

    config = {
        "model": f"{provider_id}/{model}",
        "default_agent": EXPLORE,
        "permissions": [DENY_ALL],
        "agents": {
            EXPLORE: {"mode": "primary", "permissions": [DENY_ALL, ALLOW_PYTHON]},
            FINAL: {"mode": "primary", "permissions": [DENY_ALL]},
        },
        "policies": [
            {"action": "provider.use", "resource": "*", "effect": "deny"},
            {"action": "provider.use", "resource": provider_id, "effect": "allow"},
            {"action": "websearch.use", "resource": "*", "effect": "deny"},
            {"action": "tool.use", "resource": "*", "effect": "deny"},
            {"action": "tool.use", "resource": f"{TOOL}:*", "effect": "allow"},
            {"action": "mcp.use", "resource": "*", "effect": "deny"},
            {"action": "mcp.use", "resource": "benchmark", "effect": "allow"},
            {"action": "skill.use", "resource": "*", "effect": "deny"},
        ],
        "plugins": ["-opencode.provider.vllm"],
        "snapshots": False,
        "media": {
            "image": {
                "auto_resize": False,
                "max_width": 4096,
                "max_height": 4096,
                "max_base64_bytes": 24 * 1024 * 1024,
            }
        },
        "providers": {provider_id: provider},
        "mcp": {
            "servers": {
                "benchmark": {
                    "type": "local",
                    "codemode": False,
                    "command": [
                        sys.executable,
                        "-m",
                        __package__ + ".mcp_bridge",
                        str(socket),
                    ],
                    "environment": {"PYTHONPATH": str(SOURCE_ROOT)},
                    "timeout": {"execution": max(1, int(exploration_seconds * 1000))},
                },
            },
        },
    }
    if provider_id == PROVIDER and model == vllm.GEMMA:
        # Keep the full original image set in the initial and follow-up requests.
        config["compaction"] = {"auto": False}
    return config


def tool_was_executed(part: Event) -> bool:
    if part.get("executed"):
        return True

    state = part.get("state", {})
    error = state.get("error", {})
    # OpenCode v2 timestamps dispatch even when its tool resolver rejects the name.
    unavailable = (
        state.get("status") == "error"
        and isinstance(error, dict)
        and error.get("type") == "tool.execution"
        and error.get("message")
        == f'No tool named "{part.get("name")}" is currently available. '
        "Please use a tool from the available tool list."
    )
    return bool(part.get("time", {}).get("ran")) and not unavailable


async def check_vllm(url: str, model_id: str = QWEN) -> Event:
    async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
        try:
            response = await client.get(f"{url}/models")
            response.raise_for_status()
            model = next(
                row for row in response.json()["data"] if row["id"] == model_id
            )
        except (httpx.HTTPError, KeyError, StopIteration, ValueError) as exc:
            raise RouteUnavailable(f"Expected {model_id} at {url}.") from exc
    if model.get("max_model_len") != vllm.CONTEXTS[
        model_id
    ] or not vllm.checkpoint_matches(model_id, model.get("root", "")):
        raise RouteUnavailable(f"Unexpected {model_id} checkpoint or context at {url}.")
    return model


class Server:
    def __init__(
        self: Self, client: httpx.AsyncClient, endpoint: str, model: Event | None = None
    ) -> None:
        self.client = client
        self.endpoint = endpoint
        self.model = MODEL if model is None else model
        self.tools: dict[str, PythonTool] = {}

    async def request(self: Self, method: str, path: str, **kwargs: object) -> Event:
        try:
            reply = await self.client.request(method, path, **kwargs)
            reply.raise_for_status()
            return reply.json() if reply.content else {}
        except httpx.HTTPStatusError as error:
            message = f"OpenCode {path}: HTTP {reply.status_code}: {reply.text[:2000]}"
            if reply.status_code in (401, 403, 429):
                raise RouteUnavailable(message) from error
            raise HarnessError(message) from error
        except httpx.RequestError as error:
            raise RouteUnavailable(
                f"OpenCode server unavailable during {path}."
            ) from error

    async def wait_for_model(self: Self) -> None:
        while True:
            catalog = await self.request("GET", "/api/model")
            if any(
                row["providerID"] == self.model["providerID"]
                and row["id"] == row["modelID"] == self.model["id"]
                and row["enabled"]
                for row in catalog["data"]
            ):
                return
            await asyncio.sleep(0.25)


async def server_address(process: asyncio.subprocess.Process) -> tuple[str, str]:
    assert process.stdout is not None
    address, password = "", ""
    async with asyncio.timeout(20):
        while line := await process.stdout.readline():
            text = line.decode().strip()
            if text.startswith("server listening on http://127.0.0.1:"):
                address = text.removeprefix("server listening on ")
            if text.startswith("server password "):
                password = text.removeprefix("server password ")
            if address and password:
                return address, password
    raise RouteUnavailable("OpenCode did not announce its private loopback server.")


@asynccontextmanager
async def connect(
    agent: Path,
    endpoint: str,
    runtime: Path,
    output: Path,
    exploration_seconds: float = 900,
    *,
    ark_api_key: str | None = None,
    ark_model: str = ark.MODEL,
    vllm_model: str = QWEN,
    plan_relay: relay.Relay | None = None,
) -> AsyncIterator[Server]:
    is_ark = endpoint == ark.BASE_URL
    if is_ark != bool(ark_api_key):
        raise RouteUnavailable("The Ark route requires its configured API credential.")
    runtime.mkdir()
    socket = runtime / "tool.sock"
    configuration = config(
        endpoint,
        socket,
        exploration_seconds,
        ark_model=ark_model,
        vllm_model=vllm_model,
        plan_relay=plan_relay,
    )
    write_json(runtime / "opencode.json", configuration)
    provider_id, model_id = configuration["model"].split("/", 1)
    env = {
        key: value
        for key, value in os.environ.items()
        if key in {"PATH", "LANG", "LC_ALL"}
    } | {
        "HOME": str(runtime),
        "XDG_DATA_HOME": str(runtime / "data"),
        "XDG_STATE_HOME": str(runtime / "state"),
        "XDG_CACHE_HOME": str(runtime / "cache"),
        "XDG_CONFIG_HOME": str(runtime / "config"),
        "OPENCODE_CONFIG": str(runtime / "opencode.json"),
        "OPENCODE_DISABLE_AUTOUPDATE": "true",
        "OPENCODE_DISABLE_MODELS_FETCH": "true",
        "OPENCODE_CONFIG_PROJECT_DISABLE": "true",
        "OPENCODE_DISABLE_CLAUDE_CODE": "true",
        "BENCHMARK_VLLM_API_KEY": "local-only",
    }
    if ark_api_key is not None:
        env[ark.CLIENT_KEY] = ark_api_key
    if plan_relay is not None:
        env["BENCHMARK_PLAN_RELAY_KEY"] = plan_relay.key
    log_name = "ark" if is_ark else str(urlsplit(endpoint).port)
    with (output / f"{log_name}.opencode.stderr.log").open("ab") as stderr:
        process = await asyncio.create_subprocess_exec(
            str(agent),
            "serve",
            "--hostname",
            "127.0.0.1",
            "--port",
            "0",
            cwd=runtime,
            env=env,
            start_new_session=True,
            stdout=asyncio.subprocess.PIPE,
            stderr=stderr,
        )
        try:
            address, password = await server_address(process)
            async with httpx.AsyncClient(
                base_url=address,
                auth=("opencode", password),
                timeout=httpx.Timeout(None, connect=5),
                trust_env=False,
            ) as client:
                server = Server(
                    client, endpoint, {"providerID": provider_id, "id": model_id}
                )
                async with tool_socket(server.tools, socket):
                    try:
                        async with asyncio.timeout(15):
                            await server.wait_for_model()
                    except TimeoutError as error:
                        raise RouteUnavailable(
                            f"OpenCode could not enable {model_id} at {endpoint}."
                        ) from error
                    yield server
        finally:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGTERM)
            try:
                await asyncio.wait_for(process.wait(), 5)
            except TimeoutError:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                await process.wait()


class OpenCodeSession:
    def __init__(self: Self, server: Server, session_id: str, receipts: Path) -> None:
        self.server = server
        self.id = session_id
        self.path = f"/api/session/{self.id}"
        self.receipts = receipts
        self.stages: dict[str, str] = {}
        self.finished: dict[str, Turn] = {}
        self.interrupted: set[str] = set()

    async def start(self: Self, prompt: str, images: list[Path]) -> str:
        if not images:
            await self.server.request(
                "POST", self.path + "/agent", json={"agent": FINAL}
            )
        attachments = [
            {"uri": image.as_uri(), "name": f"Image {position}.png"}
            for position, image in enumerate(images, start=1)
        ]
        result = await self.server.request(
            "POST",
            self.path + "/prompt",
            json={"text": prompt, "files": attachments},
        )
        turn = result["data"]["id"]
        self.stages[turn] = "primary" if images else "fallback"
        return turn

    async def interrupt(self: Self, turn: str) -> None:
        await self.server.request("POST", self.path + "/interrupt")
        self.interrupted.add(turn)

    async def wait(self: Self, turn: str) -> Turn:
        if turn not in self.finished:
            result = await self.collect(turn)
            self.finished[turn] = result
        return self.finished[turn]

    async def history(self: Self) -> list[Event]:
        messages: list[Event] = []
        params = {"limit": "100", "order": "asc"}
        while True:
            page = await self.server.request(
                "GET", self.path + "/message", params=params
            )
            messages.extend(page["data"])
            cursor = page["cursor"].get("next")
            if not cursor:
                return messages
            params = {"limit": "100", "cursor": cursor}

    async def collect(self: Self, turn: str) -> Turn:
        await self.server.request("POST", f"/api/experimental/session/{self.id}/wait")
        messages = await self.history()
        stage = self.stages[turn]
        for row in messages:
            for image in row.get("files", []):
                if data := image.pop("data", None):
                    image["sha256"] = sha(base64.b64decode(data))
        write_json(self.receipts / f"{stage}.messages.json", messages)
        at = next(
            (index for index, row in enumerate(messages) if row["id"] == turn), None
        )
        if at is None:
            raise HarnessError("OpenCode history is missing the submitted prompt.")
        assistants = [
            row for row in messages[at + 1 :] if row.get("type") == "assistant"
        ]
        expected_agent = EXPLORE if stage == "primary" else FINAL
        for row in assistants:
            actual = row.get("model", {})
            if (
                any(
                    actual.get(key) != value for key, value in self.server.model.items()
                )
                or actual.get("variant", "default") != "default"
                or row.get("agent") != expected_agent
            ):
                raise RouteUnavailable(
                    "OpenCode changed model or agent during the turn."
                )
            for part in row["content"]:
                if (
                    part.get("type") == "tool"
                    and (stage == "fallback" or part.get("name") != TOOL)
                    and tool_was_executed(part)
                ):
                    raise RouteUnavailable("OpenCode executed an unapproved tool.")
        usage = [row["tokens"] for row in assistants if row.get("tokens")]
        receipt = {"model_calls": len(assistants), "tokens": usage or None}
        if turn in self.interrupted:
            return Turn("", "interrupted", receipt)
        if not assistants:
            return Turn(
                "", "failed", receipt, "OpenCode returned no assistant message."
            )
        last = assistants[-1]
        answer = "".join(
            part["text"] for part in last["content"] if part["type"] == "text"
        )
        error = last.get("error")
        if error and any(
            token in json.dumps(error).lower()
            for token in ("429", "rate limit", "authentication")
        ):
            raise RouteUnavailable(str(error))
        return Turn(
            answer,
            "completed" if last.get("finish") == "stop" and not error else "failed",
            receipt,
            json.dumps(error) if error else None,
        )


@asynccontextmanager
async def session(
    server: Server,
    workspace: Path,
    tool: PythonTool,
    receipts: Path,
) -> AsyncIterator[OpenCodeSession]:
    reply = await server.request(
        "POST",
        "/api/session",
        json={
            "location": {"directory": str(workspace)},
            "title": "Spatial benchmark",
            "agent": EXPLORE,
            "model": server.model,
        },
    )
    session_id = reply["data"]["id"]
    server.tools[session_id] = tool
    try:
        yield OpenCodeSession(server, session_id, receipts)
    finally:
        server.tools.pop(session_id, None)
