"""Shared world parameters and orthographic capture chart for the arcade tile."""

from copy import deepcopy
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[int, int]
LETTERS = "ABCD"
SOURCES = (1, 2, 3)
CONTROLS = tuple(10 * i + j for i in SOURCES for j in SOURCES)
GEOMETRY = read_json(Path(__file__).with_name("geometry.json"))
SIZE = 1120, 980
FILM = {
    1: (1.13, -14, (-2.80, 0.20, 3.30), (1120, 980)),
    2: (1.18, 16, (0.0, 0.0, 3.20), (1120, 980)),
    3: (2.16, -13, (0.0, 0.0, 4.00), (1216, 1056)),
}
BENCH_CENTER = -2.80, 0.20
FRAME_HALF_MM = 412
BOARD_HALF_MM = 340
FRAME_MARKS = {
    "triangle": (-375, 370),
    "dot_1": (376, -350),
    "dot_2": (376, -382),
}
COLOR_RGB = {
    "A": (0.045, 0.23, 0.087),
    "B": (0.021, 0.105, 0.48),
    "C": (0.66, 0.285, 0.020),
    "D": (0.49, 0.046, 0.025),
}


def geometry() -> Record:
    return deepcopy(GEOMETRY) | {
        "frame_half_mm": FRAME_HALF_MM,
        "board_half_mm": BOARD_HALF_MM,
        "frame_marks_mm": {name: list(p) for name, p in FRAME_MARKS.items()},
    }


def world_name(variant: str, view: int) -> str:
    if view in SOURCES:
        return "base" if variant == "base" else "omit-2"
    if variant != "base" or view not in CONTROLS:
        raise ValueError(f"Unknown arcade capture {variant}/{view}.")
    return f"omit-{view // 10}"


def camera(view: int) -> View:
    _, _, eye, _ = FILM[view % 10]
    return View(view, f"arcade_projected_view_{view:02d}", eye, (*eye[:2], 0), 45.0)


def rotate(p: Point, q: int) -> Point:
    x, y = p
    return ((x, y), (-y, x), (-x, -y), (y, -x))[q % 4]


def viable_turns(world: Record) -> list[int]:
    radial_clearance = GEOMETRY["hole_radius"] - GEOMETRY["post_radius"]
    px, py = world["post"]
    return [
        q
        for q in range(4)
        if ((world["tile_axis"] != world["pocket_axis"]) == (q % 2 == 1))
        and any(
            (x - px) ** 2 + (y - py) ** 2 <= radial_clearance**2
            for x, y in (rotate(tuple(hole), q) for hole in world["holes"])
        )
    ]


def exact_answer(world: Record) -> tuple[int, str]:
    turns = viable_turns(world)
    if len(turns) != 1:
        raise ValueError(f"Expected one seated tile orientation, received {turns}.")

    q = turns[0]
    radius_sq = GEOMETRY["marker_radius"] ** 2
    winners = []
    for letter, marker in zip(LETTERS, world["markers"], strict=True):
        x, y = rotate(tuple(marker), -q)
        if min(0, x) ** 2 + y**2 < radius_sq:
            winners.append(letter)
    if len(winners) != 1:
        raise ValueError(f"Expected one pierced disk, received {winners}.")
    return q, winners[0]
