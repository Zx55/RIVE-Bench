"""Agent-side API for the current case's offline vision tools."""

import json
import socket
from typing import Any


def request(payload: dict[str, Any]) -> dict[str, Any]:
    with socket.socket(socket.AF_UNIX) as connection:
        connection.connect("/opt/vision-api/worker.sock")
        connection.sendall(json.dumps(payload).encode() + b"\n")
        with connection.makefile() as stream:
            result = json.load(stream)
    if not result["ok"]:
        raise RuntimeError(result["error"])
    return result


def vggt(images: list[int]) -> dict[str, Any]:
    """Estimate geometry for the given ordered one-based image numbers."""
    return request({"tool": "vggt", "images": images})


def sam2(
    image: int,
    *,
    points: list[list[float]] | None = None,
    labels: list[int] | None = None,
    box: list[float] | None = None,
) -> dict[str, Any]:
    """Segment one image using original-pixel prompts in x, y order."""
    return request(
        {"tool": "sam2", "image": image, "points": points, "labels": labels, "box": box}
    )
