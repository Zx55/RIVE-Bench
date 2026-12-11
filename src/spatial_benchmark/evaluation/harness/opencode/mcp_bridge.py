"""Relay local MCP tool calls to the evaluator-owned Unix socket."""

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from spatial_benchmark.evaluation.harness.tools import PYTHON_TOOL


async def dispatch(
    socket: Path, request: dict[str, Any], session_id: str | None = None
) -> dict[str, Any]:
    match request["method"]:
        case "initialize":
            return {
                "protocolVersion": request["params"]["protocolVersion"],
                "serverInfo": {"name": "benchmark", "version": "1"},
                "capabilities": {"tools": {}},
            }
        case "tools/list":
            return {"tools": [PYTHON_TOOL]}
        case "tools/call":
            params = request["params"]
            reader, writer = await asyncio.open_unix_connection(
                socket, limit=4 * 1024 * 1024
            )
            try:
                writer.write(
                    json.dumps(
                        {
                            "session": session_id
                            or params.get("_meta", {}).get("ai.opencode/sessionID"),
                            "tool": params["name"],
                            "arguments": params.get("arguments"),
                        }
                    ).encode()
                    + b"\n"
                )
                await writer.drain()
                outcome = json.loads(await reader.readline())
            finally:
                writer.close()
                await writer.wait_closed()
            content = [{"type": "text", "text": outcome["text"] or "(no text output)"}]
            if image := outcome.get("png"):
                content.append(
                    {"type": "image", "mimeType": "image/png", "data": image}
                )
            return {"content": content, "isError": not outcome["ok"]}
        case _:
            return {}


async def messages() -> AsyncIterator[dict[str, Any]]:
    while line := await asyncio.to_thread(sys.stdin.readline):
        yield json.loads(line)


async def serve(socket: Path, session_id: str | None = None) -> None:
    async def reply(request: dict[str, Any]) -> None:
        try:
            result = {"result": await dispatch(socket, request, session_id)}
        except (OSError, ValueError, KeyError):
            result = {
                "error": {"code": -32603, "message": "Benchmark tool unavailable."}
            }
        print(json.dumps({"jsonrpc": "2.0", "id": request["id"], **result}), flush=True)

    async with asyncio.TaskGroup() as tasks:
        async for request in messages():
            if "id" in request:
                tasks.create_task(reply(request))


if __name__ == "__main__":
    asyncio.run(serve(Path(sys.argv[1]), *sys.argv[2:]))
