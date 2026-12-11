"""Preload the two offline vision models in a shared, single-device process."""

import argparse
import asyncio
import json
import os
import time
from contextlib import suppress
from pathlib import Path
from typing import Any

from spatial_benchmark.evaluation.tools.vision_service import local_assets
from spatial_benchmark.evaluation.tools.vision_worker import (
    load_sam2,
    load_vggt,
    sam2,
    vggt,
)
from spatial_benchmark.paths import REPOSITORY_ROOT


async def serve(socket: Path, assets: dict[str, str]) -> None:
    if socket.exists():
        raise FileExistsError(socket)
    socket.parent.mkdir(parents=True, exist_ok=True)
    load_vggt(assets["vggt_source"], assets["vggt_weights"], assets["device"])
    load_sam2(assets["sam2_source"], assets["sam2_weights"], assets["device"])
    gate = asyncio.Lock()

    async def handle(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            request = json.loads(await asyncio.wait_for(reader.readline(), 5))
            if request.get("action") == "info":
                result: dict[str, Any] = {
                    "ok": True,
                    "assets": assets,
                    "model_loads": {
                        "vggt": load_vggt.cache_info().misses,
                        "sam2": load_sam2.cache_info().misses,
                    },
                }
            else:
                queued = time.monotonic()
                async with gate:
                    admitted = time.monotonic()
                    deadline = request.get("deadline")
                    if deadline is not None and admitted >= deadline:
                        raise ValueError(
                            "Case deadline expired in the resident vision queue."
                        )
                    payload = request["payload"]
                    infer = {"vggt": vggt, "sam2": sam2}[payload["tool"]]
                    output = await asyncio.to_thread(
                        infer, payload, assets, Path(request["output"])
                    )
                result = {
                    "ok": True,
                    "output": output,
                    "worker_queue_seconds": admitted - queued,
                    "worker_seconds": time.monotonic() - admitted,
                }
        except (ValueError, KeyError, OSError, RuntimeError, TimeoutError) as error:
            result = {"ok": False, "error": str(error)}
        with suppress(ConnectionError):
            writer.write(json.dumps(result).encode() + b"\n")
            await writer.drain()
        writer.close()
        with suppress(ConnectionError):
            await writer.wait_closed()

    previous_umask = os.umask(0o077)
    try:
        server = await asyncio.start_unix_server(handle, path=socket)
    finally:
        os.umask(previous_umask)
    print(f"Vision worker ready on {socket}", flush=True)
    try:
        async with server:
            await server.serve_forever()
    finally:
        socket.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    assets = local_assets(REPOSITORY_ROOT, args.device)
    try:
        asyncio.run(serve(args.socket.resolve(), assets))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
