"""Construction marks, covered work stations, and café tables in the square."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Vec2 = tuple[float, float]
Color = tuple[int, int, int]
Stage = Literal["primary", "socket-offset", "turned-bracket", "no-overview"]
STUD = (-3.0, 0.0)
COVERS = ((-3.0, 0.0), (0.0, 3.46))
PRIMARY_SOCKET = (0.0, 3.0)


@dataclass(frozen=True)
class Table:
    letter: str
    west: float
    east: float
    south: float
    north: float
    color: Color


TABLES = (
    Table("A", -0.65, 0.65, -0.90, -0.25, (54, 126, 111)),
    Table("B", -0.62, 0.62, -3.50, -2.60, (146, 71, 62)),
    Table("C", 4.80, 5.80, -0.65, 0.15, (204, 161, 71)),
    Table("D", -5.35, -4.15, -0.60, 0.20, (53, 87, 130)),
)


def socket(stage: Stage) -> Vec2:
    return (0.0, 4.0) if stage == "socket-offset" else PRIMARY_SOCKET


def tangent(stage: Stage) -> Vec2:
    return (-1.0, 2.0) if stage == "turned-bracket" else (0.0, 1.0)


def tables(stage: Stage) -> tuple[Table, ...]:
    if stage != "no-overview":
        return TABLES
    burgundy = Table("B", -0.62, 0.62, -4.55, -3.65, TABLES[1].color)
    return TABLES[:1] + (burgundy,) + TABLES[2:]


def ratio(value: float) -> Fraction:
    return Fraction(str(value))


def circle(stage: Stage) -> tuple[Fraction, Fraction, Fraction]:
    sx, sy = map(ratio, STUD)
    qx, qy = map(ratio, socket(stage))
    dx, dy = qx - sx, qy - sy
    tx, ty = map(ratio, tangent(stage))
    nx, ny = ty, -tx
    factor = (dx * dx + dy * dy) / (2 * (nx * dx + ny * dy))
    return sx + factor * nx, sy + factor * ny, (factor * nx) ** 2 + (factor * ny) ** 2


def square_span(lo: Fraction, hi: Fraction) -> tuple[Fraction, Fraction]:
    return (
        Fraction(0) if lo <= 0 <= hi else min(lo * lo, hi * hi),
        max(lo * lo, hi * hi),
    )


def radial_span(table: Table, x: Fraction, y: Fraction) -> tuple[Fraction, Fraction]:
    near_x, far_x = square_span(ratio(table.west) - x, ratio(table.east) - x)
    near_y, far_y = square_span(ratio(table.south) - y, ratio(table.north) - y)
    return near_x + near_y, far_x + far_y


def answer(stage: Stage) -> str:
    x, y, radius_squared = circle(stage)
    result = []
    for table in tables(stage):
        near, far = radial_span(table, x, y)
        if radius_squared < near or far < radius_squared:
            result.append(table.letter)
    return "".join(result)


CASE_ID = "cafe_square_rail"
TITLE = "Circular rail in a café square"
QUERY = "circle_table_footprints"
QUESTION = (
    "The new circular rail will be tangent to the mounted steel bracket at its brass stud "
    "and will pass through the round socket set in the paving. Which tables can stay where "
    "they are without the rail crossing their footprint? Select all that apply. One or more may be correct."
)
OPTIONS = {
    "A": "The teal table",
    "B": "The red table",
    "C": "The yellow table",
    "D": "The blue table",
}
CORE = (1, 2, 3)
RELEASE = (1, 4, 2, 3)
STATES: dict[str, Stage] = {"base": "primary", "twin": "socket-offset"}
PRIVATE: dict[int, tuple[int, Stage]] = {
    12: (2, "turned-bracket"),
    13: (3, "turned-bracket"),
    14: (4, "turned-bracket"),
    21: (1, "no-overview"),
    22: (2, "no-overview"),
    24: (4, "no-overview"),
}


def role_for(variant: str, identifier: int) -> tuple[int, Stage]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(
    role: int,
) -> tuple[tuple[float, float, float], tuple[float, float, float], float, int, int]:
    return {
        1: ((-4.57, -1.88, 0.98), (-3, 0.01, 0.23), 53, 1150, 900),
        2: ((0.02, 6.73, 1.01), (0.21, 3.56, 0.23), 37, 1150, 900),
        3: ((0, 0, 16), (0, 0.009, 0), 12.4, 1350, 1060),
        4: ((5.70, 2.05, 1.45), (5.30, 3.67, 0.91), 48, 1060, 890),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Square view {identifier:02d}", eye, aim, 37)


def mm(value: float) -> int:
    return round(value * 1000)


def state_record(stage: Stage) -> Record:
    tx, ty = tangent(stage)
    return {
        "stud_mm": list(map(mm, STUD)),
        "socket_mm": list(map(mm, socket(stage))),
        "normal": [round(ty), -round(tx)],
        "tables_mm": {
            t.letter: [mm(t.west), mm(t.east), mm(t.south), mm(t.north)]
            for t in tables(stage)
        },
        "answer": answer(stage),
    }


def geometry() -> Record:
    return {
        "states": {variant: state_record(stage) for variant, stage in STATES.items()},
        "controls": {
            stage: state_record(stage) for stage in ("turned-bracket", "no-overview")
        },
    }
