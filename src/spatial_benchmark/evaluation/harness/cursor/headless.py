"""Capture the Cursor print-mode event stream and terminal usage receipt."""

import asyncio
import json
import os
import signal
from contextlib import suppress
from pathlib import Path

from spatial_benchmark.evaluation.harness.cursor.acp import CursorError


async def evaluate(
    command: list[str],
    workspace: Path,
    env: dict[str, str],
    model: str,
    timeout: float | None,
    receipt_dir: Path,
) -> dict:
    with (
        (receipt_dir / "events.jsonl").open("w") as events,
        (receipt_dir / "stderr.log").open("wb") as errors,
    ):
        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=workspace,
            env=env,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=errors,
            limit=16 * 1024 * 1024,
            start_new_session=True,
        )
        assert process.stdout is not None
        reported_model = None
        result = None
        tool_calls = []
        try:
            async with asyncio.timeout(timeout):
                while line := await process.stdout.readline():
                    events.write(line.decode(errors="replace"))
                    events.flush()
                    try:
                        event = json.loads(line)
                    except ValueError:
                        continue
                    match event.get("type"), event.get("subtype"):
                        case "system", "init":
                            reported_model = event.get("model")
                            if reported_model != model:
                                raise CursorError(
                                    f"Cursor selected {reported_model!r} instead of {model!r}."
                                )
                        case "tool_call", "completed":
                            tool_calls.append(event["tool_call"])
                        case "result", _:
                            result = event
                await process.wait()
        except (TimeoutError, asyncio.CancelledError):
            if process.returncode is None:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGINT)
                with suppress(TimeoutError):
                    tail, _ = await asyncio.wait_for(process.communicate(), 5)
                    events.write(tail.decode(errors="replace"))
            raise
        finally:
            if process.returncode is None:
                process.kill()
                await process.wait()

    if reported_model != model or not result:
        raise CursorError("Cursor closed without a matching terminal receipt.")
    return {
        "answer": result.get("result") or "",
        "reported_model": reported_model,
        "cursor_session_id": result.get("session_id"),
        "stop_reason": "end_turn" if result.get("subtype") == "success" else None,
        "provider_error": result.get("is_error") or process.returncode != 0,
        "usage": result.get("usage"),
        "usage_events": [],
        "tools": tool_calls,
    }
