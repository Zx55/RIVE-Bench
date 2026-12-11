"""Read annotations bound to an exact candidate manifest."""

import math
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha


TILE_SCALE = 1_000_000


def enclosing_ticks(low: float, high: float) -> list[int]:
    if low > high:
        raise ValueError("Invalid observation interval.")
    return [math.floor(low * TILE_SCALE), math.ceil(high * TILE_SCALE)]


def packet_annotations(root: Path) -> dict[str, Any]:
    annotations = read_json(root / "observations.json")
    if annotations["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The annotations refer to a different original packet.")
    return annotations
