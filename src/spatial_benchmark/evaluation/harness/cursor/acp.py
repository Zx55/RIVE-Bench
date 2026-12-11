"""One isolated Cursor ACP session and its terminal answer."""

import asyncio
import json
from pathlib import Path
from typing import Any, TextIO

Event = dict[str, Any]


class CursorError(RuntimeError):
    """A Cursor session could not be evaluated."""


class ACP:
    def __init__(
        self,
        process: asyncio.subprocess.Process,
        events: TextIO,
        allow_compute: bool = False,
    ) -> None:
        self.process = process
        self.events = events
        self.next_id = 0
        self.answer: list[str] = []
        self.tools: dict[str, Event] = {}
        self.usage: list[Event] = []
        self.permission_requests = 0
        self.allow_compute = allow_compute

    async def send(self, event: Event) -> None:
        assert self.process.stdin is not None
        self.process.stdin.write(
            json.dumps({"jsonrpc": "2.0", **event}).encode() + b"\n"
        )
        await self.process.stdin.drain()

    async def request(self, method: str, params: Event) -> Event:
        self.next_id += 1
        request_id = self.next_id
        await self.send({"id": request_id, "method": method, "params": params})
        assert self.process.stdout is not None
        while line := await self.process.stdout.readline():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            self.events.write(json.dumps(event) + "\n")
            self.events.flush()
            if event.get("id") == request_id and "method" not in event:
                if "error" in event:
                    error = event["error"]
                    raise CursorError(
                        f"{method}: {error.get('code')} {error.get('message')}"
                    )
                return event.get("result") or {}

            await self.update(event)
        raise CursorError(f"Cursor closed its stream during {method}.")

    async def update(self, event: Event) -> None:
        method = event.get("method")
        if "id" in event:
            if method == "session/request_permission":
                self.permission_requests += 1
                call = event["params"].get("toolCall", {})
                allowed = (
                    self.allow_compute
                    and call.get("kind") == "execute"
                    and call.get("title") == "`./compute`"
                )
                decision = "allow_once" if allowed else "reject_once"
                choice = next(
                    (
                        option
                        for option in event.get("params", {}).get("options", [])
                        if option.get("kind") == decision
                    ),
                    None,
                )
                outcome = (
                    {"outcome": "selected", "optionId": choice["optionId"]}
                    if choice
                    else {"outcome": "cancelled"}
                )
                await self.send({"id": event["id"], "result": {"outcome": outcome}})
            else:
                await self.send(
                    {
                        "id": event["id"],
                        "error": {
                            "code": -32601,
                            "message": "Client capability unavailable",
                        },
                    }
                )
            return

        if method == "session/update":
            update = event["params"]["update"]
            match update.get("sessionUpdate"):
                case "agent_message_chunk":
                    content = update.get("content", {})
                    if content.get("type") == "text":
                        self.answer.append(content["text"])
                case "tool_call" | "tool_call_update":
                    key = update.get("toolCallId")
                    if key:
                        tool = self.tools.setdefault(key, {})
                        tool.update(update)
                        if isinstance(update.get("rawOutput"), dict):
                            exit_code = update["rawOutput"].get("exitCode")
                            if isinstance(exit_code, int):
                                tool["exitCode"] = exit_code
                case "usage_update":
                    self.usage.append(update)


async def evaluate(
    command: list[str],
    workspace: Path,
    cwd: str,
    env: dict[str, str],
    sandboxed: bool,
    prompt: list[Event],
    model: str,
    timeout: float,
    receipt_dir: Path,
    allow_compute: bool = False,
) -> Event:
    with (
        (receipt_dir / "events.jsonl").open("w") as events,
        (receipt_dir / "stderr.log").open("wb") as errors,
    ):
        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=workspace,
            env=env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=errors,
            limit=16 * 1024 * 1024,
            start_new_session=True,
        )
        client = ACP(process, events, allow_compute)
        try:
            async with asyncio.timeout(timeout):
                initialized = await client.request(
                    "initialize",
                    {
                        "protocolVersion": 1,
                        "clientCapabilities": {},
                        "clientInfo": {"name": "spatial-benchmark", "version": "0.1"},
                    },
                )
                if (
                    not initialized.get("agentCapabilities", {})
                    .get("promptCapabilities", {})
                    .get("image")
                ):
                    raise CursorError("Cursor ACP did not advertise image input.")

                session = await client.request(
                    "session/new", {"cwd": cwd, "mcpServers": []}
                )
                reported_model = session.get("models", {}).get("currentModelId")
                if reported_model != model:
                    raise CursorError(
                        f"Cursor selected {reported_model!r} instead of {model!r}."
                    )
                outcome = await client.request(
                    "session/prompt",
                    {"sessionId": session["sessionId"], "prompt": prompt},
                )
            return {
                "answer": "".join(client.answer),
                "cursor_session_id": session["sessionId"],
                "reported_model": reported_model,
                "stop_reason": outcome.get("stopReason"),
                "usage": outcome.get("usage"),
                "usage_events": client.usage,
                "tools": [
                    {
                        k: tool[k]
                        for k in ("toolCallId", "title", "kind", "status", "exitCode")
                        if k in tool
                    }
                    for tool in client.tools.values()
                ],
                "permission_requests": client.permission_requests,
                "workspace_isolated": sandboxed,
            }
        finally:
            if process.returncode is None:
                process.terminate()
                try:
                    await asyncio.wait_for(process.wait(), 3)
                except TimeoutError:
                    process.kill()
                    await process.wait()
