"""The verification contract implemented by each case proof recipe."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.packets.originals import VARIANTS


Record = dict[str, Any]


def paired_labels(world: Record) -> dict[str, str]:
    return {name: world[name]["answer"] for name in VARIANTS}


@dataclass(frozen=True)
class Recipe:
    query: str
    prefix: str
    source: Callable[[Path, Record, Record], Record]
    proofs: Callable[[Record, dict[str, str], Record], list[str]]
    check_geometry: Callable[[Record, Record], list[str]]
    labels: Callable[[Record], dict[str, str]] = paired_labels
    option_proofs: (
        Callable[[dict[str, str], dict[str, str], Record], list[str]] | None
    ) = None
    lean_sources: Path | None = None
    multiple_select: bool = False
