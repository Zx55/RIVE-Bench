"""Execute the only model-facing tools inside the offline case sandbox."""

import asyncio
import base64
import json
import os
import stat
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any, Self

from spatial_benchmark.evaluation.harness.sandbox import compute

PYTHON_TOOL = {
    "name": "run_python",
    "description": (
        "Run Python in the offline case workspace. Read numbered originals at "
        "images/01.png, images/02.png, etc. Save intermediate files under work/. "
        "To send a generated PNG back as an image, name it in output_png."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "code": {"type": "string"},
            "output_png": {
                "type": "string",
                "description": "Optional PNG basename written under work/.",
            },
        },
        "required": ["code"],
        "additionalProperties": False,
    },
}
TOOL_PROMPT = (
    "Use the ordered originals and answer from the supplied evidence. You may use "
    "the Python tool for image processing or spatial calculations. The offline case "
    "workspace provides images/ and work/, with Pillow, NumPy, and OpenCV."
)
IMAGE_LIMIT = 2 * 1024 * 1024
CODE_LIMIT = 64 * 1024


def png_output(work: Path, name: str) -> str:
    if not name.endswith(".png") or Path(name).name != name or "\x00" in name:
        raise ValueError("Give a PNG basename under work/.")

    fd = os.open(work / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        details = os.fstat(stream.fileno())
        if not stat.S_ISREG(details.st_mode) or details.st_size > IMAGE_LIMIT:
            raise ValueError("The output must be a regular PNG of at most 2 MiB.")
        data = stream.read(IMAGE_LIMIT + 1)
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) > IMAGE_LIMIT:
        raise ValueError("The output must be a PNG of at most 2 MiB.")
    return base64.b64encode(data).decode()


class PythonTool:
    def __init__(
        self: Self,
        sandbox: str,
        workspace: Path,
        runtime: Path,
        receipts: Path,
        deadline: float,
    ) -> None:
        self.sandbox = sandbox
        self.workspace = workspace
        self.script = runtime / "analysis.py"
        self.receipts = receipts
        self.deadline = deadline
        self.vision: tuple[Path, Path] | None = None
        self.enabled = True
        self.gate = asyncio.Lock()
        self.tasks: set[asyncio.Task[Any]] = set()
        (workspace / "work").mkdir()

    async def close(self: Self) -> None:
        self.enabled = False
        tasks = list(self.tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    async def call(self: Self, arguments: Any) -> dict[str, Any]:
        task = asyncio.current_task()
        assert task is not None
        self.tasks.add(task)
        start = time.monotonic()
        result: dict[str, Any] = {"ok": False, "text": "Tool call interrupted."}
        try:
            async with self.gate:
                if (
                    not self.enabled
                    or asyncio.get_running_loop().time() >= self.deadline
                ):
                    raise ValueError("Tools are closed for this turn.")
                if not isinstance(arguments, dict):
                    raise ValueError("Supply an object with a Python code string.")
                code = arguments.get("code")
                name = arguments.get("output_png")
                if not isinstance(code, str) or len(code.encode()) > CODE_LIMIT:
                    raise ValueError("Supply a Python code string of at most 64 KiB.")
                if name is not None and not isinstance(name, str):
                    raise ValueError("output_png must be a filename.")

                self.script.write_text(code)
                receipt = await compute(
                    self.sandbox,
                    self.workspace,
                    self.deadline,
                    self.vision,
                    self.script,
                )
                if (
                    not self.enabled
                    or asyncio.get_running_loop().time() >= self.deadline
                ):
                    raise ValueError(
                        "The exploration budget ended during the tool call."
                    )
                result = {
                    "ok": receipt["exit_code"] == 0,
                    "text": str(receipt["stdout"]) + str(receipt["stderr"]),
                }
                if result["ok"] and name:
                    result["png"] = png_output(self.workspace / "work", name)
        except (OSError, ValueError) as error:
            result = {"ok": False, "text": str(error)}
        finally:
            self.tasks.discard(task)
            event = {
                "arguments": arguments,
                "seconds": round(time.monotonic() - start, 3),
                "result": {key: value for key, value in result.items() if key != "png"},
                "returned_image": "png" in result,
            }
            with (self.receipts / "python-tools.jsonl").open("a") as log:
                log.write(json.dumps(event) + "\n")
        return result


@asynccontextmanager
async def tool_socket(
    sessions: dict[str, PythonTool], socket: Path
) -> AsyncIterator[None]:
    async def handle(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            payload = json.loads(await asyncio.wait_for(reader.readline(), 5))
            tool = sessions.get(payload.get("session"))
            if tool and payload.get("tool") == PYTHON_TOOL["name"]:
                result = await tool.call(payload.get("arguments"))
            else:
                result = {"ok": False, "text": "Tool unavailable for this session."}
            writer.write(json.dumps(result).encode() + b"\n")
            await writer.drain()
        except (ConnectionError, TimeoutError, ValueError):
            pass
        finally:
            writer.close()
            with suppress(ConnectionError):
                await writer.wait_closed()

    server = await asyncio.start_unix_server(handle, path=socket, limit=512 * 1024)
    try:
        yield
    finally:
        server.close()
        await server.wait_closed()
