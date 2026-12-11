"""Shared cable geometry and camera roles for a listening desk."""

from dataclasses import dataclass
from fractions import Fraction
from math import sqrt
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


Point = tuple[float, float, float]
XY = tuple[int, int]
SIZE = (1220, 730)
SOURCE = (1, 2, 3)
PRIVATE = tuple(10 * variation + role for variation in range(1, 4) for role in SOURCE)
QUERY = "cable_endpoint_nearest_marker"
QUESTION = (
    "These photographs show the same listening desk. The two black leads each run in one piece from a button to a rear plug. "
    "The colored badges are fixed to the cable clips. The small ivory dots in Image 3 mark the plug centers. "
    "Look straight down as in Image 3. Which lettered copper dot is closest to the center of the plug connected to the yellow button? "
    "Compare dot centers. Choose one."
)
OPTIONS = {letter: f"Dot {letter}" for letter in "ABCD"}
DOTS = ((946, -197), (995, 125), (959, 165), (935, 15))
PLUGS = ((917, -125), (917, 125))
PLUG_Z = 42
CLIP_X = (280, 740)
TURN = (385, 633)
INCLINE = 0.36
RADIUS = 5.75
BADGES = (("Red", "Cream"), ("Green", "Blue"))
FILMS = (
    (153, 0, 2.2),
    (510, -61, 2.10),
    (861, 0, 2.2),
)


@dataclass(frozen=True)
class Wiring:
    button_lane: int = 0
    crossed: bool = True
    dots: tuple[XY, ...] = DOTS

    def outlet(self: Self, entry: int) -> int:
        return 1 - entry if self.crossed else entry

    def answer(self: Self) -> str:
        x0, y0 = PLUGS[self.outlet(self.button_lane)]
        distance = {
            letter: (p[0] - x0) ** 2 + (p[1] - y0) ** 2
            for letter, p in zip(OPTIONS, self.dots, strict=True)
        }
        return min(distance, key=distance.__getitem__)

    def record(self: Self) -> Record:
        return {
            "button_lane": self.button_lane,
            "crossed": self.crossed,
            "dots": [list(p) for p in self.dots],
            "answer": self.answer(),
        }


WORLDS = {
    "base": Wiring(),
    "omit_1": Wiring(button_lane=1),
    "omit_2": Wiring(crossed=False),
    "omit_3": Wiring(dots=(*DOTS[:3], (945, 92))),
}


def role_world(variant: str, view: int) -> tuple[int, str]:
    group, role = divmod(view, 10)
    if group:
        return role, f"omit_{group}"
    return role, "omit_1" if variant == "twin" else "base"


def meters(point: Point) -> Point:
    x, y, z = point
    return x / 1000, -y / 1000, z / 1000


def port(bank: int, lane: int) -> Point:
    x = CLIP_X[bank]
    tall = (bank == 0 and lane == 0) or (bank == 1 and lane == 1)
    return (x, (-115, 115)[lane], 192 if tall else 29)


def badge(bank: int, lane: int) -> Point:
    x, y, z = port(bank, lane)
    return x, y + 19, z - 2


def cable_knots(world: Wiring, lane: int) -> tuple[Point, ...]:
    inlet = port(0, lane)
    exit_lane = world.outlet(lane)
    out = port(1, exit_lane)
    return (
        (105, (-92, 92)[lane], 31),
        (220, *inlet[1:]),
        (TURN[0], *inlet[1:]),
        (TURN[1], *out[1:]),
        (790, *out[1:]),
        (905, PLUGS[exit_lane][1], 31),
    )


def cable_at(world: Wiring, lane: int, x: float) -> Point:
    nodes = cable_knots(world, lane)
    for first, last in zip(nodes, nodes[1:]):
        if first[0] <= x <= last[0]:
            t = (x - first[0]) / (last[0] - first[0])
            s = t * t * (3 - 2 * t)
            return (
                x,
                first[1] + s * (last[1] - first[1]),
                first[2] + s * (last[2] - first[2]),
            )
    raise ValueError(f"Cable sample lies outside its end bodies at {x}")


def path_samples(world: Wiring, lane: int) -> list[Point]:
    result = []
    knots = cable_knots(world, lane)
    for first, last in zip(knots, knots[1:]):
        steps = max(1, round((last[0] - first[0]) / 5))
        for i in range(steps):
            x = float(
                Fraction(first[0])
                + (Fraction(last[0]) - Fraction(first[0])) * i / steps
            )
            result.append(cable_at(world, lane, x))
    return [*result, knots[-1]]


def overhead(role: int, world_name: str) -> bool:
    return role != 2 or world_name == "omit_2"


def view(identifier: int) -> View:
    role, name = role_world("base", identifier)
    x, plane, _ = FILMS[role - 1]
    if overhead(role, name):
        center = (x, 0.0, 0.0)
        eye = (x, 0.0, 1550.0)
    else:
        beta = sqrt(1 - INCLINE**2)
        center = (x, plane * INCLINE, -plane * beta)
        eye = (x, center[1] + 1380 * beta, center[2] + 1380 * INCLINE)
    return View(
        identifier,
        f"Listening desk role {role} · {name}",
        meters(eye),
        meters(center),
        50,
    )


def geometry() -> Record:
    return {
        "worlds": {key: state.record() for key, state in WORLDS.items()},
        "plug_centers_mm": [list(p) for p in PLUGS],
        "plug_index_height_mm": PLUG_Z,
        "clip_centers_mm": [
            [list(port(bank, lane)) for lane in range(2)] for bank in range(2)
        ],
        "crossover_x_mm": list(TURN),
        "jacket_radius_mm": RADIUS,
        "film_centers_px_per_mm": [list(p) for p in FILMS],
        "source_roles": list(SOURCE),
    }
