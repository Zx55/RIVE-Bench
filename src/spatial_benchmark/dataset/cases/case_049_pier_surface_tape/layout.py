"""Shared geometry and pure camera charts for the stone pier."""

from copy import deepcopy
from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

from .geometry import LAYOUT

CASE_ID = "pier_surface_tape"
TITLE = "Stone pier tape run"
QUERY = "shortest_exposed_pier_tape"
QUESTION = (
    "Lay a narrow maintenance tape from the blue stud center to the red stud center on the "
    "rectangular stone block. Its centerline must stay on the four upright faces or the top. "
    "Which lettered inlay interiors would the centerline cross on the shortest possible run? "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Inlay {letter}" for letter in "ABCD"}
CORE = (1, 2, 3, 4, 5)
UNIT = 0.15
P = tuple[float, float, float]
SOURCE_STATES = {"base": "base", "twin": "omit_3"}
ADDITIONAL_STATES = ("omit_1", "omit_2", "omit_4", "omit_5")
EXTRA = {
    100 + 10 * i + role: (role, state)
    for i, state in enumerate(ADDITIONAL_STATES, 1)
    for role in CORE
}


@dataclass(frozen=True)
class Range:
    face: str
    left: float
    right: float
    bottom: float
    top: float
    width: int

    def height(self: "Range") -> int:
        return round(self.width * (self.top - self.bottom) / (self.right - self.left))


ROLES = {
    1: Range("front", -0.58, 7.17, -0.45, 2.914, 1450),
    2: Range("back", -0.48, 14.50, -0.28, 6.69, 1520),
    3: Range("left", -1.93, 5.13, -0.70, 12.12, 748),
    4: Range("front", 1.83, 5.43, 2.914, 4.63, 1260),
    5: Range("front", 3.57, 8.41, 4.95, 7.53, 1340),
}


def geometry() -> Record:
    return deepcopy(LAYOUT)


def state_for(variant: str, identity: int) -> tuple[int, str]:
    return (identity, SOURCE_STATES[variant]) if identity < 100 else EXTRA[identity]


def alteration(state: str) -> Record:
    return {} if state == "base" else LAYOUT["omissions"][state[-1]]


def xyz(point: P) -> P:
    x, y, z = point
    return x * UNIT, y * UNIT, z * UNIT


def view(identity: int) -> View:
    role, _ = state_for("base", identity)
    frame = ROLES[role]
    u, z = (frame.left + frame.right) / 2, (frame.top + frame.bottom) / 2
    w, d = LAYOUT["width"], LAYOUT["depth"]
    if frame.face == "front":
        eye, aim = (u, -19, z), (u, 0, z)
    elif frame.face == "back":
        eye, aim = (w - u, d + 19, z), (w - u, d, z)
    else:
        eye, aim = (-19, d - u, z), (0, d - u, z)
    label = (
        "Blue-stud facade survey",
        "Red-stud facade survey",
        "Registered short end",
        "Low inlays",
        "Upper inlays",
    )[role - 1]
    return View(
        identity,
        label if identity < 100 else f"Control {identity} {label}",
        xyz(eye),
        xyz(aim),
        52,
    )
