"""Shared scene geometry for the reading-room chests and their camera roles."""

from dataclasses import dataclass, replace
from math import cos, radians, sin
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

SIZE = (1480, 930)
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(10 * variation + role for variation in SOURCE for role in SOURCE)
QUERY = "stowed_duck_panel"
Point = tuple[float, float, float]
XY = tuple[float, float]
RGB = tuple[int, int, int]

BODY_HALF = (840, 460)
BOLT_HALF = (760, 385)
ROOM_CENTERS = ((-1780, 2670), (1780, 2670))
RUNNER_HALF_WIDTH = 300
RUNNER_Y = (220, 2140)
RUNNER_COLORS = ((139, 103, 69), (67, 102, 102))
RUNNER_INLAYS = ((225, 201, 162), (208, 231, 221))
FLOOR_STUDS = (
    ((-2760, 2060), (149, 79, 71)),
    ((2670, 1990), (63, 99, 114)),
    ((2490, 3320), (218, 175, 85)),
    ((-2540, 3180), (120, 72, 118)),
)
BOLT = (223, 222, 219)
STRAP = (41, 53, 61)
TRANSFER_Y = 992
CHEST_TOP = 562
BOLT_Z = 569
TOY_BASE_Z = 374
INTAKE_CROP = (369, 857)
TOY = (251, 183, 54)
PAD_COLORS = (
    (187, 126, 119),
    (148, 170, 126),
    (139, 158, 183),
    (190, 156, 100),
)
INLAY = (235, 226, 196)
PANEL_WELLS = ((-2190, 2630), (-1370, 2700), (1370, 2635), (2190, 2700))
PANEL_SIZE = ((670, 620), (700, 665), (688, 612), (710, 690))

NATIVE_REFERENCE_INK = {
    "bolt": (218, 224, 230),
    "strap": (28, 35, 49),
    "toy fastener": (248, 85, 38),
    "inlay white": (240, 232, 196),
    **{f"stud {i}": color for i, (_, color) in enumerate(FLOOR_STUDS)},
    **{f"runner {i}": color for i, color in enumerate(RUNNER_COLORS)},
    **{f"runner motif {i}": color for i, color in enumerate(RUNNER_INLAYS)},
    **{
        f"panel {letter}": color
        for letter, color in zip("ABCD", PAD_COLORS, strict=True)
    },
}


@dataclass(frozen=True)
class Pose:
    center: XY
    direction: int

    def put(self: Self, point: XY) -> XY:
        return tuple(
            offset + self.direction * coordinate
            for offset, coordinate in zip(self.center, point, strict=True)
        )


@dataclass(frozen=True)
class Panel:
    name: str
    color: RGB
    center: XY
    half: XY

    @property
    def bounds(self: Self) -> tuple[float, float, float, float]:
        return (
            self.center[0] - self.half[0],
            self.center[0] + self.half[0],
            self.center[1] - self.half[1],
            self.center[1] + self.half[1],
        )

    def margin(self: Self, point: XY) -> float:
        x, y = point
        left, right, near, far = self.bounds
        return min(x - left, right - x, y - near, far - y)


@dataclass(frozen=True)
class World:
    toy: XY = (410, 125)
    branch: int = 1
    directions: tuple[int, int] = (1, -1)
    panel_names: str = "ACDB"

    def poses(self: Self) -> tuple[Pose, Pose]:
        return tuple(
            Pose(center, direction)
            for center, direction in zip(ROOM_CENTERS, self.directions, strict=True)
        )

    def panels(self: Self) -> tuple[Panel, ...]:
        panels = []
        for name, center in zip(self.panel_names, PANEL_WELLS, strict=True):
            index = ord(name) - ord("A")
            width, depth = PANEL_SIZE[index]
            panels.append(
                Panel(name, PAD_COLORS[index], center, (width / 2, depth / 2))
            )
        return tuple(panels)

    def point(self: Self) -> XY:
        return self.poses()[self.branch].put(self.toy)

    def verdict(self: Self) -> str:
        matches = [
            panel.name for panel in self.panels() if panel.margin(self.point()) > 0
        ]
        assert len(matches) == 1
        return matches[0]


BASE = World()
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, toy=(-410, 125)),
    "omit_2": replace(BASE, branch=0),
    "omit_3": replace(BASE, directions=(1, 1)),
    "omit_4": replace(BASE, panel_names="ADCB"),
}
QUESTION = (
    "The wooden duck and organizer stay fixed to their chest. The chest carrying "
    "the duck parks in the alcove at the end of the runner beneath it in the "
    "doorway. The parked chests' long edges are perpendicular to the floor-plank "
    "seams. The runners, inlays, and panels did not move when the chests were "
    "removed. While parked, which lettered panel was directly below the center of "
    "the duck's base? Choose one."
)
OPTIONS = {letter: f"Panel {letter}" for letter in "ABCD"}


@dataclass(frozen=True)
class Film:
    center: Point
    scale: float
    yaw: float
    tilt: float = 0
    height: int = SIZE[1]

    def eye(self: Self) -> Point:
        x, y, z = self.center
        angle = radians(self.tilt)
        return (x, y - 9000 * sin(angle), z + 9000 * cos(angle))


def transfer_film() -> Film:
    scale, tilt = 0.188, 40
    ymin, ymax = INTAKE_CROP
    shift = (SIZE[1] / 2 - (ymin + ymax) / 2) / scale
    return Film(
        (0, 1330 + shift * cos(radians(tilt)), 210 + shift * sin(radians(tilt))),
        scale,
        0,
        tilt,
        ymax - ymin,
    )


FILMS = {
    1: Film((0, 0, 0), 0.70, 6),
    2: transfer_film(),
    3: Film((0, 1800, 0), 0.184, 5),
    4: Film((0, 2030, 0), 0.196, 184),
}


def meters(point: Point) -> Point:
    return tuple(v / 1000 for v in point)


def role_world(variant: str, identifier: int) -> tuple[int, str]:
    group, role = divmod(identifier, 10)
    if group:
        return role, f"omit_{group}"
    return role, "omit_1" if variant == "twin" else "base"


def view(identifier: int) -> View:
    role, name = role_world("base", identifier)
    film = FILMS[role]
    return View(
        identifier,
        f"Reading room role {role} · {name}",
        meters(film.eye()),
        meters(film.center),
        50,
    )


def geometry() -> Record:
    return {
        "worlds": {
            key: {
                "toy_xy_mm": list(state.toy),
                "selected_runner": state.branch,
                "settled_pose_directions": list(state.directions),
                "floor_panels_mm": {
                    panel.name: [round(value * 2) for value in panel.bounds]
                    for panel in state.panels()
                },
                "answer": state.verdict(),
            }
            for key, state in WORLDS.items()
        },
        "panel_bounds_unit": "half millimetre",
        "closed_chest_half_extents_mm": list(BODY_HALF),
        "chest_corner_bolt_half_extents_mm": list(BOLT_HALF),
        "alcove_centers_mm": list(map(list, ROOM_CENTERS)),
        "floor_anchor_xy_mm": [list(position) for position, _ in FLOOR_STUDS],
        "source_roles": list(SOURCE),
    }
