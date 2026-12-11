"""Rigid station transforms and possible readings of the pin plate fixture."""

from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "indexing_shuttle"
TITLE = "Two-table pin-plate transfer"
QUERY = "paired_turntable_pin_entry"
QUESTION = (
    "Rotate the pin plate to the stop on its loading table, slide it onto the second "
    "table without turning, then rotate it to that table's stop. The tips all lower "
    "vertically at the final station. Which tips enter a hole? Select all that apply. "
    "One or more may be correct."
)
OPTIONS = {letter: f"Tip {letter}" for letter in "ABCD"}
NAMES = (
    "Plate gauge",
    "Loading table",
    "Two-axis guided transfer",
    "Test bridge",
    "Bench spare",
)
COLUMNS = ("origin", "east", "north")
SOURCE = (1, 2, 3, 4)
CONTROL_ROLES = {
    11: (1, "omit_plate"),
    12: (2, "omit_stop"),
    13: (3, "twin"),
    14: (4, "omit_bridge"),
}
Pt = tuple[int, int]
Variant = Literal["base", "twin", "omit_plate", "omit_stop", "omit_bridge"]

HOLES = ((-2, -1), (1, -1), (-1, 1), (2, 2))
TIPS = ((3, 2), (5, 1), (4, 4), (6, 3))
SLIDE = (4, 2)
PIVOT = (5, 2)
OUTPUT_CCW = False
GRID_MM = 120


def turn(point: Pt, ccw: bool) -> Pt:
    x, y = point
    return (-y, x) if ccw else (y, -x)


def point_add(left: Pt, right: Pt) -> Pt:
    return left[0] + right[0], left[1] + right[1]


def arrive(p: Pt, slide: Pt, pivot: Pt, ccw: bool) -> Pt:
    placed = point_add(turn(p, ccw), slide)
    relative = placed[0] - pivot[0], placed[1] - pivot[1]
    return point_add(turn(relative, OUTPUT_CCW), pivot)


def state(variant: str) -> Record:
    holes = ((-2, 0), *HOLES[1:]) if variant == "omit_plate" else HOLES
    ccw = variant != "omit_stop"
    slide = (3, 2) if variant == "twin" else SLIDE
    tips = ((1, 0), *TIPS[1:]) if variant == "omit_bridge" else TIPS
    arrivals = [arrive(hole, slide, PIVOT, ccw) for hole in holes]
    answer = "".join(
        letter for letter, tip in zip("ABCD", tips, strict=True) if tip in arrivals
    )
    if not answer:
        raise ValueError(f"The control {variant} must retain a true option.")

    return {
        "holes": [list(point) for point in holes],
        "slide": list(slide),
        "pivot": list(PIVOT),
        "loading_ccw": ccw,
        "output_ccw": OUTPUT_CCW,
        "tips": [list(point) for point in tips],
        "answer": answer,
    }


def geometry() -> Record:
    names = ("base", "twin", "omit_plate", "omit_stop", "omit_bridge")
    return {
        "grid_mm": GRID_MM,
        "tip_radius_mm": 9,
        "hole_radius_mm": 44,
        "states": {name: state(name) for name in names},
    }


def view(number: int) -> View:
    role, _ = CONTROL_ROLES.get(number, (number, "base"))
    name = NAMES[role - 1]
    if number in CONTROL_ROLES:
        name += " control"
    return View(number, name, (0, 0, 13), (0, 0, 0), 50)


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))
