"""Shared mill yard geometry and camera definitions."""

from copy import deepcopy
from dataclasses import dataclass
from math import radians

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import DATA

CASE_ID = "mill_rail_turns"
TITLE = "Mill rail turns"
QUERY = "continuous_bounded_rail_turn"
QUESTION = (
    "The two bench photos show the same rigid rail. In each turn, start with the rail aligned entirely "
    "in one straight arm and finish aligned entirely in the other. Keep it in one horizontal plane and "
    "wholly inside the lane without touching the guides. Which turns can it make? Select all that apply. "
    "One or more may be correct."
)
OPTIONS = {letter: f"Turn {letter}" for letter in "ABCD"}
CORE = (1, 2, 3, 4, 5, 6)
STATES = {"base": "base", "twin": "5"}
ADDITIONAL_STATES = ("1", "2", "3", "4", "6")
EXTRA = {
    100 + 10 * i + j: (j, state)
    for i, state in enumerate(ADDITIONAL_STATES, 1)
    for j in CORE
}
P = tuple[float, float, float]


@dataclass(frozen=True)
class Frame:
    center: tuple[float, float]
    span: float
    width: int
    height: int
    angle: float = 0


ROLES = {
    1: Frame((-1.01, 0.018), 3.30, 1520, 665),
    2: Frame((1.155, 0.018), 3.59, 1520, 665),
    3: Frame((-1.765, -2.135), 10.70, 1400, 1400),
    4: Frame((-1.765, -2.135), 10.70, 1400, 1400, radians(180)),
    5: Frame((-1.765, -2.135), 10.70, 1400, 1400, radians(-90)),
    6: Frame((-1.765, -2.135), 10.70, 1400, 1400, radians(90)),
}


def geometry() -> Record:
    return deepcopy(DATA)


def state_for(variant: str, view: int) -> tuple[int, str]:
    return (view, STATES[variant]) if view < 100 else EXTRA[view]


def view(identifier: int) -> View:
    role, _ = state_for("base", identifier)
    camera = ROLES[role]
    x, y = camera.center
    label = ("Rail left cap", "Rail right cap", "Turn A", "Turn B", "Turn C", "Turn D")[
        role - 1
    ]
    return View(
        identifier,
        label if identifier < 100 else f"Survey {identifier} {label}",
        (x, y, 14),
        (x, y, 0),
        52,
    )
