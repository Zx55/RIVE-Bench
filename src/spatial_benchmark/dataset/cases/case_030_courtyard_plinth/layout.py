"""The exact courtyard, support geometry, and fixed camera pool."""

from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CONFIG = Path(__file__).with_name("geometry.json")
LAYOUT = read_json(CONFIG)
LETTERS = "ABCD"
ORIGINALS = (1, 2, 3, 4)
STATE_NAMES = ("base", "twin", *(f"omit_{i}" for i in ORIGINALS))
SHADE = ("amber", "blue", "red", "green")
WORLDS = LAYOUT["worlds"]


def geometry() -> Record:
    return read_json(CONFIG)


def source_for_view(view: int) -> int:
    return view % 10


def state_for_view(view: int, variant: str) -> str:
    return f"omit_{view // 10}" if view >= 10 else variant


def camera(view: int) -> View:
    source = source_for_view(view)
    chart = LAYOUT["camera_pool"][str(source)]
    name = ("Tipped cabinet", "Former bay", "Eye socket", "Target rail")[source - 1]
    return View(
        view,
        name if source == view else f"{name} omission {view // 10}",
        tuple(chart["eye"]),
        tuple(chart["aim"]),
        50,
    )


def body_y(state: str, *, old: bool = True) -> tuple[int, int]:
    data = WORLDS[state]
    lo, hi = (value + data["base_shift"] for value in LAYOUT["plinth"]["body_y"])
    return (-hi, -lo) if old and data["yaw_180"] else (lo, hi)


def former_pads(state: str) -> dict[str, tuple[int, int]]:
    sign = -1 if WORLDS[state]["yaw_180"] else 1
    return {
        pad["shape"]: tuple(sign * p for p in pad["center"])
        for pad in LAYOUT["plinth"]["pads"]
    }


def station(state: str) -> tuple[int, int]:
    return LAYOUT["observer"][0], WORLDS[state]["station_y"]


def targets(state: str) -> dict[str, tuple[int, int]]:
    positions = {
        name: tuple(value["center"]) for name, value in LAYOUT["targets"].items()
    }
    if WORLDS[state]["target_swap"]:
        positions["C"], positions["D"] = positions["D"], positions["C"]
    return positions


def at_x(eye: tuple[int, int], target: tuple[int, int], x: int) -> Fraction:
    return eye[1] + Fraction(x - eye[0], target[0] - eye[0]) * (target[1] - eye[1])


def answer(state: str) -> str:
    lo, hi = body_y(state)
    eye = station(state)
    hits = []
    for name, point in targets(state).items():
        ends = [at_x(eye, point, x) for x in LAYOUT["plinth"]["x"]]
        if lo <= max(ends) and min(ends) <= hi:
            hits.append(name)
    if len(hits) != 1:
        raise ValueError(f"The authored state {state} has {len(hits)} blocked centers.")
    return hits[0]
