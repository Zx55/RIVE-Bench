"""Exact spillway geometry and calibrated camera contract."""

from dataclasses import dataclass, replace
from fractions import Fraction as Q
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point as Point3
from spatial_benchmark.dataset.case import View

Point = tuple[Q, Q]
Limits = tuple[Q, Q]
WIDTH = Q(8)
CURB = Q(6)
HIGH_CORNER = Q("4.05")
MILLIMETRES_PER_TILE = 650


@dataclass(frozen=True)
class Mouth:
    letter: str
    edges: Limits


@dataclass(frozen=True)
class Spillway:
    fall_x: Q
    fall_y: Q
    start: Point
    mouths: tuple[Mouth, ...]

    def height(self: Self, x: Q, y: Q) -> Q:
        return HIGH_CORNER - self.fall_x * x - self.fall_y * y

    def encounter(self: Self) -> Q:
        x, y = self.start
        assert self.fall_x > 0 and self.fall_y > 0
        assert 0 < x < WIDTH and 0 < y < CURB

        advance = (CURB - y) / self.fall_y
        encounter_x = x + advance * self.fall_x
        assert 0 < encounter_x < WIDTH

        return encounter_x

    def answer(self: Self) -> str:
        hit = self.encounter()
        letters = [
            mouth.letter
            for mouth in self.mouths
            if mouth.edges[0] < hit < mouth.edges[1]
        ]
        if len(letters) != 1:
            raise ValueError(f"The ray at {hit} gives {letters}.")

        return letters[0]


BASE = Spillway(
    fall_x=Q("0.24"),
    fall_y=Q("0.32"),
    start=(Q("1.40"), Q("1.80")),
    mouths=(
        Mouth("A", (Q("2.02"), Q("3.34"))),
        Mouth("B", (Q("5.78"), Q("7.85"))),
        Mouth("C", (Q("3.63"), Q("5.63"))),
        Mouth("D", (Q("0.70"), Q("1.85"))),
    ),
)
WORLDS = {
    "base": BASE,
    "omit-1": replace(BASE, fall_x=Q("0.086")),
    "omit-2": replace(BASE, fall_y=Q("0.193")),
    "omit-3": replace(BASE, start=(Q("3.18"), Q("1.80"))),
    "omit-4": replace(
        BASE,
        mouths=(
            BASE.mouths[0],
            BASE.mouths[1],
            Mouth("C", (Q("0.60"), Q("1.82"))),
            Mouth("D", (Q("3.61"), Q("5.64"))),
        ),
    ),
}
EXPECTED = "CABBD"
for (name, world), expected in zip(WORLDS.items(), EXPECTED, strict=True):
    assert world.answer() == expected, name
    assert world.height(WIDTH, CURB) > 0
    ordered = sorted(mouth.edges for mouth in world.mouths)
    assert all(a[1] < b[0] for a, b in zip(ordered, ordered[1:], strict=False))

TILE = MILLIMETRES_PER_TILE / 1000
SIZE = (1400, 840)
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(index * 10 + role for index in SOURCE for role in SOURCE)
OPTIONS = {letter: f"Opening {letter}" for letter in "ABCD"}
QUERY = "spillway_first_steepest_descent_opening"
QUESTION = (
    "The paved apron is one plane on a shared square grid. Its two edge elevations "
    "are square-on with equal horizontal and vertical scales. One profile follows "
    "the rows toward the orange end, the other the columns toward the blue curb. "
    "The rails with spirit vials are level, and the pale round marks on each upper "
    "edge have the apron height there. The plan views are overhead. From the round "
    "brass disk's center, follow a straight line of steepest descent to the first "
    "boundary. Which opening at the blue curb does the line reach strictly between "
    "its jambs? Choose one."
)
INLAYS = ((1, 3), (7, 3), (1, 4), (7, 4))
PROFILE_FIT = {1: (0.30, 7.68), 2: (0.23, 5.85)}
LEVEL_Z = {1: 1.64, 2: 1.80}
LEVEL_FIT = {1: (0.34, 7.60), 2: (0.24, 5.76)}


@dataclass(frozen=True)
class Film:
    eye: Point3
    target: Point3
    pitch_px: float


FILMS = {
    1: Film((4, -11, 2.53), (4, 0, 2.53), 154),
    2: Film((-11, 3, 2.55), (0, 3, 2.55), 212),
    3: Film((4, 1.67, 15), (4, 1.67, 0), 154),
    4: Film((4, 5.24, 15), (4, 5.24, 0), 154),
}


def role_world(variant: str, index: int) -> tuple[int, str]:
    if index in SOURCE:
        return index, "base" if variant == "base" else "omit-1"
    return index % 10, f"omit-{index // 10}"


def meters(point: Point3) -> Point3:
    x, y, z = point
    return TILE * x, TILE * y, TILE * z


def view(index: int) -> View:
    role = index % 10
    names = {
        1: "Orange-axis surveyed elevation",
        2: "Blue-axis surveyed elevation",
        3: "Overhead starting marker",
        4: "Reversed overhead receiving curb",
    }
    suffix = "" if index in SOURCE else f" · omission {index // 10}"
    film = FILMS[role]
    return View(index, names[role] + suffix, meters(film.eye), meters(film.target), 62)


def scene_layout() -> Record:
    return {
        "opening_options": OPTIONS,
        "tile_mm": MILLIMETRES_PER_TILE,
        "high_corner": str(HIGH_CORNER),
        "width": str(WIDTH),
        "curb": str(CURB),
        "uninterrupted_planar_apron": True,
        "plan_inlays_tiles": [list(crossing) for crossing in INLAYS],
        "profile_mark_axis_tiles": {str(k): list(v) for k, v in PROFILE_FIT.items()},
        "level_mark_axis_tiles": {str(k): list(v) for k, v in LEVEL_FIT.items()},
        "level_height_tiles": {str(k): v for k, v in LEVEL_Z.items()},
        "worlds": {
            name: {
                "fall_x": str(world.fall_x),
                "fall_y": str(world.fall_y),
                "start": list(map(str, world.start)),
                "openings": {m.letter: list(map(str, m.edges)) for m in world.mouths},
                "first_hit": str(world.encounter()),
                "answer": world.answer(),
            }
            for name, world in WORLDS.items()
        },
    }
