"""Signed projections of a concealed pointer and four fixed spare directions."""

from dataclasses import dataclass
from math import acos, degrees, hypot
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Mode = Literal["primary", "x-reversed", "y-reversed", "spokes-swapped"]
Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]
ANCHORS = ((-2.41, -1.84), (2.41, -1.84), (-2.41, 1.84), (2.41, 1.84))
SPOTS = ((-4.04, 4.32), (-1.35, 4.32), (1.35, 4.32), (4.04, 4.32))


@dataclass(frozen=True)
class Spoke:
    letter: str
    place: int
    direction: Vec2
    color: Color


SPOKES = (
    Spoke("A", 0, (-0.90, 0.22), (55, 127, 120)),
    Spoke("B", 1, (0.85, 0.89), (177, 136, 66)),
    Spoke("C", 2, (0.35, -0.95), (73, 104, 166)),
    Spoke("D", 3, (-0.70, -0.75), (138, 90, 148)),
)


def tip(mode: Mode) -> Vec2:
    return (
        -0.80 if mode == "x-reversed" else 0.80,
        -1.30 if mode == "y-reversed" else 1.30,
    )


def spokes(mode: Mode) -> tuple[Spoke, ...]:
    if mode != "spokes-swapped":
        return SPOKES
    a, b, c, d = SPOKES
    return (
        Spoke("A", b.place, b.direction, a.color),
        Spoke("B", a.place, a.direction, b.color),
        c,
        d,
    )


def dot(a: Vec2, b: Vec2) -> float:
    return a[0] * b[0] + a[1] * b[1]


def degrees_between(a: Vec2, b: Vec2) -> float:
    return degrees(acos(dot(a, b) / (hypot(*a) * hypot(*b))))


def answer(mode: Mode) -> str:
    return "".join(s.letter for s in spokes(mode) if dot(tip(mode), s.direction) < 0)


CASE_ID = "sculpture_pointer"
TITLE = "The covered sculpture pointer"
QUERY = "signed_plan_obtuse_spokes"
QUESTION = (
    "The brass tab hangs directly below the hidden pointer's base, and the red tab hangs directly below its tip. "
    "Looking straight down, which colored spokes form an angle greater than 90° with the pointer? "
    "Use the direction from each round base to its tip. Select all that apply. One or more may be correct."
)
OPTIONS = {
    "A": "The teal spoke",
    "B": "The ochre spoke",
    "C": "The blue spoke",
    "D": "The violet spoke",
}
CORE = (1, 2, 3)
RELEASE = (4, 1, 2, 3)
STATES: dict[str, Mode] = {"base": "primary", "twin": "spokes-swapped"}
PRIVATE: dict[int, tuple[int, Mode]] = {
    **{role + 10: (role, "x-reversed") for role in (1, 2, 3, 4)},
    **{role + 20: (role, "y-reversed") for role in (1, 2, 3, 4)},
}
TAB_COORDINATE_ERROR_MM = 20
SPOKE_COMPONENT_ERROR_MM = 24


def role_for(variant: str, identifier: int) -> tuple[int, Mode]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((0, -8, 1.67), (0, 0, 1.67), 3.24, 1480, 875),
        2: ((-8, 0, 1.67), (0, 0, 1.67), 3.24, 1480, 875),
        3: ((0, 1.31, 14), (0, 1.31, 0), 8.90, 1585, 1090),
        4: ((4.50, -5.37, 1.70), (4.98, -3.76, 0.79), 43, 1220, 950),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Sculpture workshop {identifier:02d}", eye, aim, 36)


def millimeters(point: Vec2) -> list[int]:
    return [round(1000 * x) for x in point]


def measurements(mode: Mode) -> Record:
    return {
        "pointer_mm": millimeters(tip(mode)),
        "spokes": {
            spoke.letter: {
                "jig": spoke.place,
                "direction_mm": millimeters(spoke.direction),
            }
            for spoke in spokes(mode)
        },
        "answer": answer(mode),
    }


def geometry() -> Record:
    return {
        "states": {name: measurements(mode) for name, mode in STATES.items()},
        "controls": {mode: measurements(mode) for mode in ("x-reversed", "y-reversed")},
        "pointer_base_mm": [0, 0],
        "anchors_mm": [millimeters(point) for point in ANCHORS],
        "height_mm": 2490,
        "component_envelopes_mm": [TAB_COORDINATE_ERROR_MM, SPOKE_COMPONENT_ERROR_MM],
    }
