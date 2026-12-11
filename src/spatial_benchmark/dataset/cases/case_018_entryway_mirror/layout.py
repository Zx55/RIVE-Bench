"""Metric geometry shared by the entryway diagrams, renderer, and checker."""

from dataclasses import asdict
from typing import Any

from spatial_benchmark.dataset.layouts.indoor import Box, FramedOpening, TileGrid

TILES = TileGrid(0.48, range(-6, 6), range(-6, 9), 0.004)
TILE = TILES.spacing
MIRROR_X = -2.195
BACK_WALL = 4.32
DOOR = FramedOpening((-0.52, 0.54), 0.06, 0.02, 2.16, (-0.11, 0.11))
DOOR_BOTTOM, DOOR_TOP = DOOR.bottom, DOOR.top
DOOR_DEPTH = DOOR.depth
DOOR_EDGES = DOOR.clear_edges
MAT = (-0.64, -1.51)
EYE_HEIGHT = 1.56
BENCH_SEAT = Box("shoe-bench-seat", (0, 3.93, 0.49), (2.63, 0.60, 0.085))
HALL_RUNNER = Box("hall-runner", (-0.12, 1.90, 0.012), (0.83, 2.05, 0.014))
UMBRELLA_Y, UMBRELLA_Z = 4.18, 1.69
POSITIONS = {"base": 1.13, "twin": -1.13}


def geometry() -> dict[str, Any]:
    return {
        "tile": TILE,
        "mirror_x": MIRROR_X,
        "back_wall": BACK_WALL,
        "door_edges": DOOR_EDGES,
        "door_height": (DOOR_BOTTOM, DOOR_TOP),
        "door_depth": DOOR_DEPTH,
        "observer": (*MAT, EYE_HEIGHT),
        "furnishings": {box.id: asdict(box) for box in (BENCH_SEAT, HALL_RUNNER)},
        "variants": {
            name: {"umbrella": (x, UMBRELLA_Y, UMBRELLA_Z)}
            for name, x in POSITIONS.items()
        },
    }
