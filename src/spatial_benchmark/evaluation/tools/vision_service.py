"""Case-scoped transport for offline perception requests."""

import asyncio
import json
import math
import os
import subprocess
import sys
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any
from uuid import uuid4

from PIL import Image


async def resident_request(socket: str, payload: dict[str, Any]) -> dict[str, Any]:
    reader, writer = await asyncio.open_unix_connection(socket)
    try:
        writer.write(json.dumps(payload).encode() + b"\n")
        await writer.drain()
        result = json.loads(await reader.readline())
        if not result["ok"]:
            raise ValueError(result["error"])
        return result
    finally:
        writer.close()
        with suppress(ConnectionError):
            await writer.wait_closed()


async def resident_assets(socket: Path) -> dict[str, str]:
    endpoint = str(socket.resolve())
    async with asyncio.timeout(5):
        reply = await resident_request(endpoint, {"action": "info"})
    return reply["assets"] | {"worker_socket": endpoint}


def local_assets(root: Path, device: str) -> dict[str, str]:
    assets = {
        "vggt_source": root / "third-party/vggt",
        "vggt_weights": root / "assets/models/VGGT-1B-860abec7937d/model.safetensors",
        "sam2_source": root / "work_dirs/vision-runtime/sam2",
        "sam2_weights": root / "assets/models/sam2.1-hiera-small/sam2.1_hiera_small.pt",
    }
    for path in assets.values():
        if not path.exists():
            raise ValueError(f"Missing offline vision asset: {path}")
    revisions = {
        source.replace("_source", "_revision"): subprocess.check_output(
            ["git", "-C", str(assets[source]), "rev-parse", "HEAD"],
            text=True,
            timeout=10,
        ).strip()
        for source in ("vggt_source", "sam2_source")
    }
    return (
        {name: str(path.resolve()) for name, path in assets.items()}
        | revisions
        | {"device": device}
    )


def validated(payload: Any, originals: Path) -> dict[str, Any]:
    if not isinstance(payload, dict) or payload.get("tool") not in ("vggt", "sam2"):
        raise ValueError("Unknown vision tool.")
    tool = payload["tool"]
    numbers = payload.get("images") if tool == "vggt" else [payload.get("image")]
    if (
        not isinstance(numbers, list)
        or not numbers
        or any(type(i) is not int or not 1 <= i <= 99 for i in numbers)
    ):
        raise ValueError("Use one-based image numbers.")
    paths = [originals / f"{i:02}.png" for i in numbers]
    if len(set(numbers)) != len(numbers) or any(not path.is_file() for path in paths):
        raise ValueError("Image numbers must identify distinct originals in this case.")
    data = {"tool": tool, "paths": [str(path) for path in paths]}
    if tool == "vggt":
        return data | {"images": numbers}

    points, labels, box = (payload.get(key) for key in ("points", "labels", "box"))
    if points is None and box is None:
        raise ValueError("SAM 2 requires points or a box.")
    with Image.open(paths[0]) as image:
        width, height = image.size

    def coordinate(value: Any, bound: int) -> bool:
        return (
            type(value) in (int, float) and 0 <= value < bound and math.isfinite(value)
        )

    if points is not None:
        if (
            not isinstance(points, list)
            or not points
            or any(
                not isinstance(p, list)
                or len(p) != 2
                or not coordinate(p[0], width)
                or not coordinate(p[1], height)
                for p in points
            )
        ):
            raise ValueError("Points must use original pixel coordinates.")
        if (
            not isinstance(labels, list)
            or len(labels) != len(points)
            or any(type(i) is not int or i not in (0, 1) for i in labels)
        ):
            raise ValueError("Provide one 0 or 1 label per point.")
    elif labels is not None:
        raise ValueError("Point labels require points.")
    if box is not None and (
        not isinstance(box, list)
        or len(box) != 4
        or not all(
            coordinate(v, b)
            for v, b in zip(box, (width, height, width, height), strict=True)
        )
        or not (box[0] < box[2] and box[1] < box[3])
    ):
        raise ValueError("Box must be an ordered in-frame [x1, y1, x2, y2] list.")
    return data | {"image": numbers[0], "points": points, "labels": labels, "box": box}


@asynccontextmanager
async def serve(
    originals: Path,
    runtime: Path,
    receipts: Path,
    assets: dict[str, str],
    gate: asyncio.Semaphore,
    deadline: float | None = None,
) -> AsyncIterator[tuple[Path, Path]]:
    outputs = receipts / "vision_outputs"
    outputs.mkdir(exist_ok=True)
    socket = runtime / "vision.sock"
    tasks: set[asyncio.Task[None]] = set()

    async def handle(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        request_id = uuid4().hex
        started = time.monotonic()
        queue_seconds = None
        payload = None
        result: dict[str, Any] = {"ok": False, "error": "Vision request cancelled."}
        try:
            raw = await asyncio.wait_for(reader.readline(), 2)
            payload = validated(json.loads(raw), originals)
            dest = outputs / request_id
            dest.mkdir()
            if socket_address := assets.get("worker_socket"):
                reply = await resident_request(
                    socket_address,
                    {
                        "action": "run",
                        "payload": payload,
                        "output": str(dest),
                        "deadline": deadline,
                    },
                )
                queue_seconds = reply["worker_queue_seconds"]
                output = reply["output"]
                (dest / "result.json").write_text(json.dumps(output) + "\n")
            else:
                request = runtime / f"vision-{request_id}.json"
                request.write_text(json.dumps({"payload": payload, "assets": assets}))
                async with gate:
                    queue_seconds = time.monotonic() - started
                    with (receipts / f"vision-{request_id}.log").open("wb") as log:
                        process = await asyncio.create_subprocess_exec(
                            sys.executable,
                            "-m",
                            "spatial_benchmark.evaluation.tools.vision_worker",
                            str(request),
                            str(dest),
                            stdout=log,
                            stderr=log,
                            env=os.environ
                            | {
                                "HF_HUB_OFFLINE": "1",
                                "TRANSFORMERS_OFFLINE": "1",
                                "OMP_NUM_THREADS": "4",
                            },
                        )
                        try:
                            if await process.wait() != 0:
                                raise ValueError(
                                    "Vision model did not produce a result. See the tool receipt."
                                )
                        finally:
                            if process.returncode is None:
                                process.kill()
                                await process.wait()
                output = json.loads((dest / "result.json").read_text())
            result = {
                "ok": True,
                "directory": f"vision_outputs/{request_id}",
            } | output
        except (TimeoutError, ValueError, OSError) as error:
            result = {"ok": False, "error": str(error)}
        finally:
            audit = {
                "id": request_id,
                "request": payload,
                "queue_seconds": queue_seconds,
                "seconds": time.monotonic() - started,
                "result": result,
            }
            with (receipts / "vision-tools.jsonl").open("a") as log:
                log.write(json.dumps(audit) + "\n")
            with suppress(ConnectionError):
                writer.write(json.dumps(result).encode())
                await writer.drain()
            writer.close()
            with suppress(ConnectionError):
                await writer.wait_closed()

    def connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        task = asyncio.create_task(handle(reader, writer))
        tasks.add(task)
        task.add_done_callback(tasks.discard)

    server = await asyncio.start_unix_server(connect, path=socket)
    os.chmod(socket, 0o600)
    try:
        yield socket, outputs
    finally:
        server.close()
        pending = list(tasks)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        await server.wait_closed()
