"""Exact courtyard worlds and the fixed three-camera source contract."""

from dataclasses import dataclass, replace
from fractions import Fraction as F
from math import sqrt

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point, View

SIZE = (1280, 1050)
TILE = 0.4
POST = (F(5), F(-9, 2))
HEIGHTS = (F(2), F(3), F(5))
STAKE_FOOTS = ((F("7.05"), F("0.10")), (F("10.70"), F("7.70")))
TAG_RADII = (0.245, 0.36)
SOURCE = (1, 2, 3)
PRIVATE = (21, 22, 23, 31, 32, 33)
OPTIONS = {letter: f"Tile {letter}" for letter in "ABCD"}
QUERY = "shadow_cord_segment_tile"
QUESTION = (
    "The level paving and tile grid stay fixed. The shadow shots share the same "
    "direct sunlight. The blue post cap is two tile widths directly above its foot. "
    "The round and triangular tags are parallel to the floor, with centers three "
    "and five tile widths high respectively. The straight cord joins those centers. "
    "Which marked tile had any part of the cord directly above its interior? Choose "
    "one."
)
Point2 = tuple[F, F]
Tile = tuple[int, int]


@dataclass(frozen=True)
class Courtyard:
    shift: Point2
    low: Point2
    high: Point2
    marks: tuple[Tile, Tile, Tile, Tile]


@dataclass(frozen=True)
class Film:
    center: tuple[float, float]
    pixels_per_tile: float
    cosine: float = 1.0


FILMS = {
    1: Film((3.7, -4.39), 238.0, 0.82),
    2: Film((3.25, 3.05), 218.0),
    3: Film((5.65, 2.75), 119.0),
}
ANCHORS = {
    1: ((2, -6), (3, -6), (4, -6), (6, -6), (2, -3), (3, -3), (4, -3), (6, -3)),
    2: ((1, 1), (2, 1), (4, 1), (5, 1), (1, 5), (2, 5), (4, 5), (5, 5)),
    3: ((1, -1), (4, -1), (7, -1), (10, -1), (1, 6), (4, 6), (7, 6), (10, 6)),
}
BASE = Courtyard(
    (F("-1.3"), F("0.4")),
    (F("7.4"), F("2.2")),
    (F("9.5"), F("2.9")),
    ((8, 5), (8, 0), (8, 2), (3, 3)),
)


def project(point: Point2, height: F, shift: Point2) -> Point2:
    return point[0] + height * shift[0], point[1] + height * shift[1]


OPPOSITE = (BASE.shift[0], -BASE.shift[1])
STATES = {
    "base": BASE,
    "omit_1": replace(
        BASE,
        shift=OPPOSITE,
        low=project(project(BASE.low, HEIGHTS[1], BASE.shift), -HEIGHTS[1], OPPOSITE),
        high=project(project(BASE.high, HEIGHTS[2], BASE.shift), -HEIGHTS[2], OPPOSITE),
    ),
    "omit_2": replace(
        BASE, low=(BASE.low[0], BASE.low[1] - 2), high=(BASE.high[0], BASE.high[1] - 2)
    ),
    "omit_3": replace(
        BASE, marks=(BASE.marks[0], BASE.marks[1], BASE.marks[3], BASE.marks[2])
    ),
}


def intersects(low: Point2, high: Point2, tile: Tile) -> bool:
    start, stop = F(0), F(1)
    for a, b, edge in zip(low, high, tile, strict=True):
        if a == b:
            if not edge < a < edge + 1:
                return False
            continue
        first, last = sorted(((edge - a) / (b - a), (edge + 1 - a) / (b - a)))
        start, stop = max(start, first), min(stop, last)
    return start < stop


def answer(world: Courtyard) -> str:
    return "".join(
        letter
        for letter, tile in zip(OPTIONS, world.marks, strict=True)
        if intersects(world.low, world.high, tile)
    )


def role_world(variant: str, view: int) -> tuple[int, str]:
    if view in SOURCE:
        return view, "base" if variant == "base" else "omit_1"
    return view % 10, f"omit_{view // 10}"


def millitiles(point: Point2) -> list[int]:
    values = [number * 1000 for number in point]
    if any(value.denominator != 1 for value in values):
        raise ValueError("Coordinate must be exact in millitiles.")
    return [int(value) for value in values]


def meters(point: Point) -> Point:
    return point[0] * TILE, point[1] * TILE, point[2] * TILE


def geometry() -> Record:
    return {
        "tile_mm": int(TILE * 1000),
        "anchor_charts": {
            str(key): [list(pt) for pt in row] for key, row in ANCHORS.items()
        },
        "post_millitiles": millitiles(POST),
        "stake_millitiles": [millitiles(pair) for pair in STAKE_FOOTS],
        "heights_tiles": list(map(int, HEIGHTS)),
        "worlds": {
            label: {
                "shift_millitiles": millitiles(world.shift),
                "low_millitiles": millitiles(world.low),
                "high_millitiles": millitiles(world.high),
                "marks_tiles": [list(tile) for tile in world.marks],
                "answer": answer(world),
            }
            for label, world in STATES.items()
        },
    }


def view(view_id: int) -> View:
    role = view_id % 10
    film = FILMS[role]
    cx, cy = film.center
    distance = 10
    eye = (cx, cy - distance * sqrt(1 - film.cosine**2), distance * film.cosine)
    names = {
        1: "Calibrated blue post",
        2: "Cord and end-tag shadows",
        3: "Marked tile positions",
    }
    suffix = "" if view_id in SOURCE else f" · omission {view_id // 10}"
    return View(view_id, names[role] + suffix, meters(eye), meters((cx, cy, 0)), 40)
