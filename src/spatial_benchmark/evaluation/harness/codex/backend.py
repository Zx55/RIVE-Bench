"""Drive subscription-backed Codex threads through the App Server."""

import asyncio
import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any, Self, TextIO

from spatial_benchmark.evaluation.harness.session import (
    Event,
    HarnessError,
    RouteUnavailable,
    Turn,
)
from spatial_benchmark.evaluation.harness.tools import PYTHON_TOOL, PythonTool

MODEL = "gpt-5.6-sol"
EFFORT = "high"
MODELS = (MODEL, "gpt-6.2-sol")
EFFORTS = ("medium", EFFORT)
CONFIG = """forced_login_method = "chatgpt"
cli_auth_credentials_store = "file"
web_search = "disabled"
approval_policy = "never"
default_permissions = "benchmark"
project_doc_max_bytes = 0

[permissions.benchmark.filesystem]
":minimal" = "read"

[permissions.benchmark.network]
enabled = false

[features]
shell_tool = false
unified_exec = false
apps = false
browser_use = false
browser_use_external = false
in_app_browser = false
computer_use = false
remote_plugin = false
skill_mcp_dependency_install = false
workspace_dependencies = false
multi_agent = false
"""
DISALLOWED_ITEMS = {
    "commandExecution",
    "fileChange",
    "mcpToolCall",
    "collabAgentToolCall",
    "webSearch",
    "imageGeneration",
    "workspaceDependencySetup",
}
TOKEN_FIELDS = (
    "inputTokens",
    "cachedInputTokens",
    "outputTokens",
    "reasoningOutputTokens",
    "totalTokens",
)


def route_error(error: Event) -> HarnessError:
    detail = str(error.get("message") or error)
    tags = json.dumps(error).lower()
    if any(
        name in tags
        for name in (
            "usagelimit",
            "usage limit",
            "rate limit",
            "ratelimit",
            "unauthorized",
            "modelnotfound",
            "model not found",
            "not supported",
            "not available",
            "spend control",
        )
    ) or error.get("code") in (401, 403, 429):
        return RouteUnavailable(detail)
    return HarnessError(detail)


class AppServer:
    def __init__(self: Self, process: asyncio.subprocess.Process) -> None:
        self.process = process
        self.sequence = 0
        self.pending: dict[int, asyncio.Future[Event]] = {}
        self.threads: dict[str, CodexSession] = {}
        self.handlers: set[asyncio.Task[None]] = set()
        self.reader = asyncio.create_task(self.read())

    async def send(self: Self, event: Event) -> None:
        writer = self.process.stdin
        assert writer is not None
        writer.write(json.dumps(event).encode() + b"\n")
        await writer.drain()

    async def request(self: Self, method: str, params: Event) -> Event:
        if self.reader.done():
            raise RouteUnavailable("Codex App Server disconnected.")
        self.sequence += 1
        number = self.sequence
        future: asyncio.Future[Event] = asyncio.get_running_loop().create_future()
        self.pending[number] = future
        try:
            await self.send({"id": number, "method": method, "params": params})
            reply = await future
        finally:
            self.pending.pop(number, None)

        if "error" in reply:
            raise route_error(reply["error"])
        return reply.get("result") or {}

    async def read(self: Self) -> None:
        stdout = self.process.stdout
        assert stdout is not None
        try:
            while line := await stdout.readline():
                event = json.loads(line)
                method = event.get("method")
                if method is None:
                    pending = self.pending.get(event.get("id"))
                    if pending is not None and not pending.done():
                        pending.set_result(event)
                    continue

                params = event.get("params", {})
                session = self.threads.get(params.get("threadId"))
                if "id" in event:
                    handler = asyncio.create_task(self.handle(event, session))
                    self.handlers.add(handler)
                    handler.add_done_callback(self.handlers.discard)
                elif session:
                    session.notify(event)
        finally:
            for future in self.pending.values():
                if not future.done():
                    future.set_exception(
                        RouteUnavailable("Codex App Server disconnected.")
                    )
            for session in self.threads.values():
                session.events.put_nowait({"method": "server/disconnected"})

    async def handle(self: Self, event: Event, session: "CodexSession | None") -> None:
        params = event.get("params", {})
        method = event["method"]
        response: dict[str, Any] = {"id": event["id"]}
        if (
            method == "item/tool/call"
            and session
            and params.get("tool") == PYTHON_TOOL["name"]
        ):
            try:
                outcome = await session.tool.call(params.get("arguments"))
            except asyncio.CancelledError:
                outcome = {"ok": False, "text": "Tools are closed for this turn."}
            items = [
                {"type": "inputText", "text": outcome["text"] or "(no text output)"}
            ]
            if image := outcome.get("png"):
                items.append(
                    {"type": "inputImage", "imageUrl": f"data:image/png;base64,{image}"}
                )
            response["result"] = {"success": outcome["ok"], "contentItems": items}
        else:
            response["error"] = {
                "code": -32601,
                "message": "Tool capability unavailable.",
            }
            if session:
                session.notify({"method": "benchmark/unexpectedTool", "params": params})
        with suppress(BrokenPipeError, ConnectionError):
            await self.send(response)

    async def shutdown(self: Self) -> None:
        self.reader.cancel()
        for handler in list(self.handlers):
            handler.cancel()
        await asyncio.gather(self.reader, *self.handlers, return_exceptions=True)
        with suppress(ProcessLookupError):
            self.process.terminate()
        try:
            await asyncio.wait_for(self.process.wait(), 3)
        except TimeoutError:
            with suppress(ProcessLookupError):
                self.process.kill()
            await self.process.wait()


@asynccontextmanager
async def connect(
    agent: Path,
    runtime: Path,
    output: Path,
) -> AsyncIterator[AppServer]:
    auth = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "auth.json"
    if not auth.is_file():
        raise RouteUnavailable("Codex evaluation requires a ChatGPT CLI file login.")

    home = runtime / "codex-home"
    home.mkdir(mode=0o700)
    (home / "auth.json").symlink_to(auth.resolve())
    (home / "config.toml").write_text(CONFIG)
    env = {
        key: value
        for key, value in os.environ.items()
        if key
        in {
            "PATH",
            "LANG",
            "LC_ALL",
            "SSL_CERT_FILE",
            "SSL_CERT_DIR",
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
            "NO_PROXY",
            "http_proxy",
            "https_proxy",
            "all_proxy",
            "no_proxy",
        }
    } | {"CODEX_HOME": str(home), "HOME": str(home)}
    with (output / "app-server.stderr.log").open("ab") as stderr:
        process = await asyncio.create_subprocess_exec(
            str(agent),
            "app-server",
            "--listen",
            "stdio://",
            cwd=runtime,
            env=env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=stderr,
            limit=32 * 1024 * 1024,
        )
        server = AppServer(process)
        try:
            async with asyncio.timeout(20):
                await server.request(
                    "initialize",
                    {
                        "clientInfo": {"name": "spatial-benchmark", "version": "1"},
                        "capabilities": {"experimentalApi": True},
                    },
                )
                await server.send({"method": "initialized"})
                account = await server.request("account/read", {})
                if (account.get("account") or {}).get("type") != "chatgpt":
                    raise RouteUnavailable(
                        "The Codex account is not a ChatGPT subscription."
                    )
            yield server
        finally:
            await server.shutdown()


async def require_model(server: AppServer, model: str, effort: str) -> None:
    params: Event = {"includeHidden": True, "limit": 100}
    while True:
        reply = await server.request("model/list", params)
        for entry in reply["data"]:
            if entry["model"] != model:
                continue
            efforts = {
                row["reasoningEffort"] for row in entry["supportedReasoningEfforts"]
            }
            if effort in efforts and "image" in entry.get(
                "inputModalities", ["text", "image"]
            ):
                return
        if not (cursor := reply.get("nextCursor")):
            raise RouteUnavailable(
                f"The Codex account does not advertise {model} with {effort} and image input."
            )
        params["cursor"] = cursor


class CodexSession:
    def __init__(
        self: Self,
        server: AppServer,
        thread: str,
        tool: PythonTool,
        log: TextIO,
        model: str,
        effort: str,
    ) -> None:
        self.server = server
        self.id = thread
        self.tool = tool
        self.log = log
        self.model = model
        self.effort = effort
        self.events: asyncio.Queue[Event] = asyncio.Queue()
        self.turns: dict[str, Turn] = {}
        self.messages: dict[str, list[Event]] = {}
        self.usage: dict[str, list[Event]] = {}
        self.totals: Event = {}
        self.invalid: str | None = None

    def notify(self: Self, event: Event) -> None:
        self.log.write(json.dumps(event) + "\n")
        self.log.flush()
        self.events.put_nowait(event)

    async def start(self: Self, prompt: str, images: list[Path]) -> str:
        content: list[Event] = []
        for position, image in enumerate(images, start=1):
            content.extend(
                [
                    {"type": "text", "text": f"Image {position}"},
                    {"type": "localImage", "path": str(image)},
                ]
            )
        content.append({"type": "text", "text": prompt})
        reply = await self.server.request(
            "turn/start",
            {
                "threadId": self.id,
                "model": self.model,
                "effort": self.effort,
                "input": content,
            },
        )
        return reply["turn"]["id"]

    async def interrupt(self: Self, turn: str) -> None:
        while not self.events.empty():
            self.collect(self.events.get_nowait())
        if turn not in self.turns:
            await self.server.request(
                "turn/interrupt", {"threadId": self.id, "turnId": turn}
            )

    async def wait(self: Self, turn: str) -> Turn:
        while turn not in self.turns:
            self.collect(await self.events.get())
        return self.turns[turn]

    def collect(self: Self, event: Event) -> None:
        method = event["method"]
        params = event.get("params", {})
        turn = params.get("turnId")
        item = params.get("item", {})
        if method == "server/disconnected":
            raise RouteUnavailable("Codex App Server disconnected.")
        if method == "model/rerouted" and params.get("toModel") != self.model:
            self.invalid = "Codex re-routed the request to another model."
        if method == "benchmark/unexpectedTool" or (
            method == "item/started" and item.get("type") in DISALLOWED_ITEMS
        ):
            self.invalid = "Codex attempted an unapproved built-in tool."
        if method == "item/completed" and item.get("type") == "agentMessage":
            self.messages.setdefault(turn, []).append(item)
        if method == "thread/tokenUsage/updated":
            self.usage.setdefault(turn, []).append(params["tokenUsage"])
        if method == "turn/completed":
            terminal = params["turn"]
            self.store_turn(terminal)

    def store_turn(self: Self, terminal: Event) -> None:
        turn = terminal["id"]
        items = self.messages.get(turn, [])
        final = [item["text"] for item in items if item.get("phase") == "final_answer"]
        if not final:
            final = [
                item["text"] for item in items if item.get("phase") != "commentary"
            ][-1:]

        snapshots = self.usage.get(turn, [])
        usage = None
        if snapshots:
            total = snapshots[-1]["total"]
            usage = {
                field: total[field] - self.totals.get(field, 0)
                for field in TOKEN_FIELDS
                if field in total and total[field] >= self.totals.get(field, 0)
            } | {"observed_usage_events": len(snapshots)}
            self.totals = total

        if self.invalid:
            raise RouteUnavailable(self.invalid)
        if terminal.get("error"):
            error = route_error(terminal["error"])
            if isinstance(error, RouteUnavailable):
                raise error
        self.turns[turn] = Turn(
            "\n".join(final),
            terminal["status"],
            usage,
            (terminal.get("error") or {}).get("message"),
        )


@asynccontextmanager
async def session(
    server: AppServer,
    workspace: Path,
    tool: PythonTool,
    receipts: Path,
    *,
    model: str = MODEL,
    effort: str = EFFORT,
) -> AsyncIterator[CodexSession]:
    reply = await server.request(
        "thread/start",
        {
            "cwd": str(workspace),
            "model": model,
            "config": {"model_reasoning_effort": effort},
            "modelProvider": "openai",
            "allowProviderModelFallback": False,
            "approvalPolicy": "never",
            "permissions": "benchmark",
            "ephemeral": True,
            "dynamicTools": [{"type": "function", **PYTHON_TOOL}],
        },
    )
    policy = reply.get("activePermissionProfile") or {}
    if (
        reply["model"] != model
        or reply["modelProvider"] != "openai"
        or reply.get("reasoningEffort") != effort
    ):
        raise RouteUnavailable(
            f"Codex did not confirm the locked model and effort: {model} {effort}."
        )
    if reply.get("approvalPolicy") != "never" or policy.get("id") != "benchmark":
        raise RouteUnavailable(
            "Codex did not activate the isolated permission profile."
        )

    thread = reply["thread"]["id"]
    with (receipts / "events.jsonl").open("w") as log:
        connection = CodexSession(server, thread, tool, log, model, effort)
        server.threads[thread] = connection
        try:
            yield connection
        finally:
            server.threads.pop(thread, None)
            if not server.reader.done():
                with suppress(HarnessError, TimeoutError, OSError):
                    async with asyncio.timeout(5):
                        await server.request("thread/unsubscribe", {"threadId": thread})
