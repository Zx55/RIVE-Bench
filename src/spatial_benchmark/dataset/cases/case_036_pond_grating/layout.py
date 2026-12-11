"""Exact pond, aperture and camera geometry shared by authoring stages."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[float, float, float]
SIZE = (1240, 875)
COSINE = Fraction(3, 5)
SINE = Fraction(4, 5)
INDEX = Fraction(4, 3)
SLOPE = Fraction(3, 4)
STRAIGHT = Fraction(4, 3)
INDEX_BAND = (1330, 1337)
FORWARD: Point = (0.8, 0.0, -0.6)
BASIN_X = (-2.34, 9.0)
BASIN_Y = (-2.10, 2.10)
SQUARE = 3
DISK_RADIUS = 0.12
MARKER_Y_MM = 200
APERTURE_HALF_X = 280
APERTURE_HALF_Y = 410
STAFF_X = 1.17
DEPTH_Y = 6.5
RAIL_Y = -3.75
WET_SCALE = 236.0
WET_ORIGIN = 258.0
DEPTH_SCALE = 245.0
RAIL_SCALE = 324.0
PLAN_SCALE = 177.0
PLAN_ORIGIN = 232.0
LABEL_SCALE = 1000
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(10 * i + j for i in range(1, 5) for j in SOURCE) + (51,)
EXPECTED = {"base": "D", "omit_1": "A", "omit_2": "B", "omit_3": "B", "omit_4": "A"}
QUERY = "refracted_pond_floor_in_translated_aperture"
OPTIONS = {letter: f"Hatch {letter}" for letter in "ABCD"}
QUESTION = (
    "The yellow disk lies on the flat pond floor, parallel to the surface. The "
    "viewer's parallel rays slope toward the Orange End along the bank axis. The "
    "four red surface marks form a 3 m square and stay fixed in plan. Use "
    "refractive indices 1 for air and 1.330–1.337 for water. On the depth staff the "
    "blue and bronze lines mark the surface and floor. The two longest ticks are 1 "
    "m apart.\n\n"
    "The pond floor is screened with the grating parked. Slide the grating from the "
    "green Parked stop to the orange Service stop toward the Orange End without "
    "turning it. Which hatch interior is now directly above the disk's center? "
    "Choose one."
)


@dataclass(frozen=True)
class Pond:
    disk_x_tenth_mm: int
    depth_mm: int
    throw_mm: int
    parked_x_mm: tuple[int, int, int, int]

    @property
    def disk_x(self: Self) -> Fraction:
        return Fraction(self.disk_x_tenth_mm, 10 * LABEL_SCALE)

    @property
    def depth(self: Self) -> Fraction:
        return Fraction(self.depth_mm, LABEL_SCALE)

    @property
    def crossing(self: Self) -> Fraction:
        return self.disk_x - self.depth * SLOPE

    def answer(self: Self, x: Fraction) -> str:
        return "".join(
            letter
            for letter, center in zip(OPTIONS, self.parked_x_mm, strict=True)
            if Fraction(center + self.throw_mm - APERTURE_HALF_X, LABEL_SCALE)
            < x
            < Fraction(center + self.throw_mm + APERTURE_HALF_X, LABEL_SCALE)
        )

    def record(self: Self) -> Record:
        return {
            "disk_x_tenth_mm": self.disk_x_tenth_mm,
            "depth_mm": self.depth_mm,
            "throw_mm": self.throw_mm,
            "parked_x_mm": list(self.parked_x_mm),
            "water_entry_x_m": str(self.crossing),
            "world_answer": self.answer(self.disk_x),
        }


PARKED = (3410, 2150, 3985, 2800)
WORLDS = {
    "base": Pond(32000, 1950, 400, PARKED),
    "omit_1": Pond(38100, 1950, 400, PARKED),
    "omit_2": Pond(25625, 1100, 400, PARKED),
    "omit_3": Pond(32000, 1950, 1050, PARKED),
    "omit_4": Pond(32000, 1950, 400, (2800, 2100, 3985, 3420)),
}


def resolve(variant: str, identifier: int) -> tuple[int, str]:
    group, role = divmod(identifier, 10)
    if group == 5:
        return role, "air"
    if group:
        return role, f"omit_{group}"
    return role, "omit_1" if variant == "twin" else "base"


def view(identifier: int) -> View:
    role, name = resolve("base", identifier)
    if role == 1:
        x = (SIZE[0] / 2 - WET_ORIGIN) / (WET_SCALE * float(COSINE))
        target = (x, 0, 0)
        eye = (x - 8 * FORWARD[0], 0, -8 * FORWARD[2])
    elif role == 2:
        target = (0, DEPTH_Y, -0.98)
        eye = (0, DEPTH_Y - 3.8, -0.98)
    elif role == 3:
        target = (0.79, RAIL_Y, 0)
        eye = (0.79, RAIL_Y, 6)
    else:
        x = (SIZE[0] / 2 - PLAN_ORIGIN) / PLAN_SCALE
        target = (x, 0, 0)
        eye = (x, 0, 8)
    return View(identifier, f"Pond role {role} · {name}", eye, target, 50)


def geometry() -> Record:
    return {
        "description": "A real planar refractive interface and independently translated hatch rectangles",
        "calibration_square_mm": SQUARE * LABEL_SCALE,
        "source_index_milli": list(INDEX_BAND),
        "cos_air": str(COSINE),
        "ior": str(INDEX),
        "water_slope": str(SLOPE),
        "floor_x_limits_m": list(BASIN_X),
        "floor_y_limits_m": list(BASIN_Y),
        "disk_radius_mm": round(DISK_RADIUS * LABEL_SCALE),
        "disk_cross_m": MARKER_Y_MM / LABEL_SCALE,
        "hatch_half_mm": [APERTURE_HALF_X, APERTURE_HALF_Y],
        "worlds": {name: world.record() for name, world in WORLDS.items()},
    }
