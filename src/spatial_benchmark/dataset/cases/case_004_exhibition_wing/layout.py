"""Scene geometry, camera roles and interventions for the exhibition wing."""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from math import cos, radians, sin
from itertools import pairwise

from spatial_benchmark.dataset.case import View
from typing import Self

TILE_MM = 400
WIDTH, HEIGHT = 1600, 1200
FOCAL = 1010.0
ROW_Y = 4.0
GLOBE_Z = 3.04
GLOBE_RADIUS = 0.25
WITNESS_HALF = 0.115
GLOBE_COLOR = (226, 54, 57)
ROW_COLOR = (107, 166, 181)
PANEL_COLORS = ((119, 99, 76), (137, 112, 86), (159, 128, 98))
Point = tuple[float, float, float]
Band = tuple[float, float]
PlanePoint = tuple[float, float]
UNIT = Fraction
SCREEN = ((1.74, 6.26), (1.92, 2.08), (1.44, 4.35))


@dataclass(frozen=True)
class Camera:
    eye: Point
    heading: float

    def chart(self: Self, point: Point) -> Point:
        x, y, z = (v - u for v, u in zip(point, self.eye, strict=True))
        angle = radians(self.heading)
        return (
            x * cos(angle) - y * sin(angle),
            z,
            x * sin(angle) + y * cos(angle),
        )

    def pixel(self: Self, point: Point) -> tuple[float, float]:
        right, up, depth = self.chart(point)
        if depth <= 0:
            raise ValueError(f"Point is behind the camera: {point}.")
        return WIDTH / 2 + FOCAL * right / depth, HEIGHT / 2 - FOCAL * up / depth


CAMERAS = (Camera((-2.1, -2.25, 3.06), 40.0), Camera((10.1, -2.25, 3.06), -40.0))


@dataclass(frozen=True)
class CompassMat:
    name: str
    x: Fraction
    y: Fraction
    heading_y: int

    def left(self: Self, light_x: Fraction) -> bool:
        return self.heading_y * (self.x - light_x) > 0


MATS = (
    CompassMat("A", Fraction("1.65"), Fraction("-2.12"), 1),
    CompassMat("B", Fraction("-1.45"), Fraction("-1.91"), 1),
    CompassMat("C", Fraction("1.45"), Fraction("-2.05"), -1),
    CompassMat("D", Fraction("-1.65"), Fraction("-2.23"), -1),
)


@dataclass(frozen=True)
class World:
    steps_x: tuple[int, int, int]
    lamp_x: Fraction
    mats: tuple[CompassMat, ...]

    def positions(self: Self) -> dict[str, tuple[int, int]]:
        rows_y = (0, 7, 14, 22)
        x = (0, self.steps_x[0], sum(self.steps_x[:2]), sum(self.steps_x))
        return dict(
            zip(
                ("origin", "green", "amber", "blue"),
                zip(x, rows_y, strict=True),
                strict=True,
            )
        )

    def target_global_x(self: Self) -> Fraction:
        return self.lamp_x + sum(self.steps_x)

    def answer(self: Self) -> str:
        x = self.target_global_x()
        return "".join(mat.name for mat in self.mats if mat.left(x))


def swap_two(
    mats: tuple[CompassMat, ...], first: int, second: int
) -> tuple[CompassMat, ...]:
    output = list(mats)
    for old, other in ((first, second), (second, first)):
        output[old] = replace(mats[old], x=mats[other].x)
    return tuple(output)


BASE = World((4, -10, 2), Fraction(4), MATS)
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, lamp_x=Fraction("1.30")),
    "omit_2": replace(BASE, lamp_x=Fraction("6.70")),
    "omit_3": replace(BASE, steps_x=(7, -10, 2)),
    "omit_4": replace(BASE, steps_x=(4, -13, 2)),
    "omit_5": replace(BASE, steps_x=(4, -10, 5)),
    "omit_6": replace(BASE, mats=swap_two(MATS, 0, 1)),
    "omit_7": replace(BASE, mats=swap_two(MATS, 2, 3)),
}
EXPECTED = dict(
    zip(WORLDS, ("AD", "AB", "CD", "CD", "AB", "CD", "BD", "AC"), strict=True)
)


TILE = TILE_MM / 1000
SOURCE = tuple(range(1, 8))
PRIVATE = tuple(10 * change + role for change in SOURCE for role in SOURCE) + (81, 82)
STATES = WORLDS | {
    "edge_1": replace(BASE, lamp_x=Fraction("2.81")),
    "edge_2": replace(BASE, lamp_x=Fraction("5.19")),
}
OPTIONS = {letter: f"Mat {letter}" for letter in "ABCD"}
QUERY = "opposed_lamp_exclusion_then_registered_left"
QUESTION = (
    "The lit red globe stayed directly above the row of equally spaced blue-gray "
    "floor studs, between its ends. The studs are one tile apart. The dark blue "
    "strip crosses the first stud at right angles to the shelf. The level "
    "display-board shots cover the globe's entire possible image range, and only "
    "the board can hide it.\n\n"
    "The whole wing shares one square grid. Mosaic centers lie on grout crossings, "
    "the pale arrows point toward the same end, and the charcoal seam and center "
    "share a grout line. The blue strip continues into the display room. Standing "
    "at each lettered mat's center and facing along its arrow, at which mats would "
    "the globe be strictly to your left in plan view, even if behind you? Select "
    "all that apply. One or more may be correct."
)
BRASS = (210, 169, 86)
BLUE_STRIP = (67, 106, 145)
MOSAIC = {
    "origin": (62, 67, 68),
    "green": (77, 126, 105),
    "amber": (190, 130, 58),
    "blue": (81, 127, 164),
}
ARROW = (227, 231, 213)
NOTCH = (254, 240, 205)
MAT_COLOR = (105, 74, 105)
MAT_ARROW = (237, 211, 174)
MARK_INK = (245, 235, 212)
ROOM_SHIFT = {6: -4, 7: -10}
LINK_PITCH = (86, 66, 89)
LINK_WIDTH = (1100, 1450, 608)
LINK_HEIGHT = 1020
LENS = FOCAL * 36 / WIDTH
PANEL = PANEL_COLORS[0]


@dataclass(frozen=True)
class Survey:
    size: tuple[int, int]
    center: tuple[float, float]
    pitch: float
    sign: int = 1

    def bounds(self: Self) -> tuple[Band, Band]:
        output = []
        for dim, middle in zip(self.size, self.center, strict=True):
            half = dim / (2 * self.pitch)
            output.append((middle - half, middle + half))
        return output[0], output[1]


def chart(world: World, role: int) -> Survey:
    if role >= 6:
        return Survey((1010, 680), (0, -1.10 + ROOM_SHIFT[role]), 138)
    i = role - 3
    (x, y), (X, Y) = tuple(world.positions().values())[i : i + 2]
    direction = -1 if role == 4 else 1
    return Survey(
        (LINK_WIDTH[i], LINK_HEIGHT),
        ((x + X - (3 if role == 4 else 0)) / 2, (y + Y) / 2),
        LINK_PITCH[i],
        direction,
    )


def side_offset(start: int, stop: int, y: float, a: float, b: float) -> float:
    fraction = min(1.0, max(0.0, (y - a) / (b - a)))
    return start + fraction * (stop - start)


def connector_centers(world: World) -> tuple[tuple[float, float], ...]:
    origin, green, amber, blue = (p[0] for p in world.positions().values())
    return (
        (origin, -15),
        (origin, 1.25),
        (green, 2.40),
        (green, 9.58),
        (amber, 12.02),
        (amber, 18.32),
        (blue, 19.58),
        (blue, 27.2),
    )


def offset(world: World, y: float) -> float:
    for (a, lower), (b, upper) in pairwise(connector_centers(world)):
        if lower <= y <= upper:
            return side_offset(int(a), int(b), y, lower, upper)
    raise ValueError(f"No room at row {y}.")


def role_world(variant: str, capture: int) -> tuple[int, str]:
    if capture >= 80:
        return capture % 10, f"edge_{capture % 10}"
    if capture >= 10:
        return capture % 10, f"omit_{capture // 10}"
    return capture, "omit_1" if variant == "twin" else "base"


def meters(point: Point) -> Point:
    return point[0] * TILE, point[1] * TILE, point[2] * TILE


def room_camera(world: World, role: int) -> Camera:
    base = CAMERAS[role - 1]
    x, y = world.positions()["blue"]
    return Camera((base.eye[0] + x, base.eye[1] + y, base.eye[2]), base.heading)


def view(identifier: int) -> View:
    role, _ = role_world("base", identifier)
    if role < 3:
        camera = room_camera(BASE, role)
        x, y, z = camera.eye
        theta = radians(camera.heading)
        eye = meters(camera.eye)
        look = meters((x + sin(theta), y + cos(theta), z))
    else:
        x, y = chart(BASE, role).center
        eye, look = meters((x, y, 19)), meters((x, y, 0))
    return View(identifier, f"Wing photograph {identifier}", eye, look, LENS)


def geometry() -> dict[str, object]:
    return {
        "tile_mm": TILE_MM,
        "globe_row_tiles": ROW_Y,
        "globe_z_tiles": GLOBE_Z,
        "opaque_board_tiles": [list(bounds) for bounds in SCREEN],
        "mosaic_rows_tiles": [0, 7, 14, 22],
        "camera_optical_contract": "Level obliques and fixed-axis vertical surveys",
        "full_support_prism_blue_tiles": [[-0.28, 8.28], [3.75, 4.25], [1.71, 3.29]],
        "worlds": {
            key: {
                "steps_x": list(world.steps_x),
                "lamp_millitiles": int(1000 * world.lamp_x),
                "mats_millitiles": {mat.name: int(1000 * mat.x) for mat in world.mats},
                "mat_faces_exhibition": {
                    mat.name: mat.heading_y == 1 for mat in world.mats
                },
                "connector_centers_xy_tiles": [
                    list(p) for p in connector_centers(world)
                ],
                "lattice_xy_tiles": {
                    name: list(p) for name, p in world.positions().items()
                },
                "answer": world.answer(),
            }
            for key, world in STATES.items()
        },
    }
