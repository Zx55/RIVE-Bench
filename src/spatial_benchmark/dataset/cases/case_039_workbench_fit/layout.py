"""Metric geometry and answer-changing stop positions."""

from typing import Any

from spatial_benchmark.dataset.case import INDOOR_TILE_M

BIN = (0.48, 0.68, 0.43)
BAY_WIDTH, BAY_HEIGHT = 1.04, 0.65
BAY_FRONT, BENCH_BACK = 0.0, 1.51
SIDE_VIEW = 5
OCCLUDED_WIDTHS = {"bin": 1.10, "bay": 0.38}


def usable_depth(twin: bool) -> float:
    return 0.34 if twin else 1.26


def world_query(twin: bool) -> dict[str, Any]:
    margins = (BAY_WIDTH - BIN[0], usable_depth(twin) - BIN[1], BAY_HEIGHT - BIN[2])
    return {
        "answer": "A" if min(margins) > 0 else "B",
        "width_depth_height_margins_m": margins,
    }


def geometry(twin: bool) -> dict[str, Any]:
    return {
        "bin": BIN,
        "tile": INDOOR_TILE_M,
        "bay_width": BAY_WIDTH,
        "bay_height": BAY_HEIGHT,
        "usable_depth": usable_depth(twin),
    }
