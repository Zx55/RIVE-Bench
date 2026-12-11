"""Run the Cursor Python tool outside the authenticated process namespace."""

import asyncio
import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from spatial_benchmark.evaluation.harness.sandbox import compute

LAUNCHER = """#!/usr/bin/python3
import json
import socket
import sys

with socket.socket(socket.AF_UNIX) as connection:
    connection.connect("/benchmark/.compute.sock")
    connection.sendall(b"run\\n")
    with connection.makefile() as response:
        result = json.load(response)
print(result["stdout"], end="")
print(result["stderr"], end="", file=sys.stderr)
sys.exit(result["exit_code"])
"""


@asynccontextmanager
async def serve(
    bwrap: str,
    workspace: Path,
    runtime: Path,
    deadline: float | None = None,
    vision: tuple[Path, Path] | None = None,
) -> AsyncIterator[tuple[Path, Path]]:
    """Expose only one fixed local Python command to the Cursor workspace."""
    (workspace / "work").mkdir()
    wrapper = runtime / "compute"
    wrapper.write_text(LAUNCHER)
    wrapper.chmod(0o500)
    socket = runtime / "compute.sock"
    gate = asyncio.Lock()
    handlers: set[asyncio.Task[None]] = set()

    async def handle(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            if await asyncio.wait_for(reader.readexactly(4), 1) == b"run\n":
                async with gate:
                    result = await compute(bwrap, workspace, deadline, vision)
                writer.write(json.dumps(result).encode())
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError, TimeoutError):
            pass
        finally:
            writer.close()
            with suppress(ConnectionError):
                await writer.wait_closed()

    def connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        task = asyncio.create_task(handle(reader, writer))
        handlers.add(task)
        task.add_done_callback(handlers.discard)

    server = await asyncio.start_unix_server(connect, path=socket)
    os.chmod(socket, 0o600)
    try:
        yield wrapper, socket
    finally:
        server.close()
        pending = list(handlers)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        await server.wait_closed()
