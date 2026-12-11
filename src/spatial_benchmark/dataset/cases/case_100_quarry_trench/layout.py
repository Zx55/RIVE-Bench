"""Sealed portions of a two-slope quarry bed and the calibration reservoir."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    PAINT,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis

CASE_ID = "quarry_trench"
TITLE = "Quarry basin capacity"
QUESTION = (
    "Which marked cuts can each hold all the water from the full tank without exceeding the black fill line? "
    "The sealed cuts share one planar bed and the same visible unit grid. "
    "The marked cut corners lie exactly on grid intersections, and the bed-profile and gauge markers lie exactly on whole ticks. "
    "Select all that apply. One or more choices may be correct."
)
OPTIONS = {letter: f"Cut {letter}" for letter in "ABCD"}
QUERY = "positive_water_capacity_between_planar_bed_and_line"
CELLS = ((0, 2, 3, 4), (4, 6, 0, 1), (0, 1, 1, 2), (1, 6, 1, 3))
NAMES = (
    "east",
    "north",
    "held",
    "tank",
    *(f"{letter}{side}" for letter in "ABCD" for side in ("x0", "x1", "y0", "y1")),
)
BASE = dict(zip(NAMES, (1, 2, 7, 3, *(v for cell in CELLS for v in cell)), strict=True))
TWIN = BASE | {"tank": 4}


def volume_numerator(state: dict[str, int], letter: str) -> int:
    a, b, h = (state[key] for key in ("east", "north", "held"))
    vals = [
        max(0, h - a * state[f"{letter}x{x}"] - b * state[f"{letter}y{y}"]) ** 3
        for x in (0, 1)
        for y in (0, 1)
    ]
    return vals[0] - vals[1] - vals[2] + vals[3]


def answer(state: dict[str, int]) -> str:
    threshold = 6 * state["east"] * state["north"] * state["tank"]
    return "".join(
        letter for letter in "ABCD" if volume_numerator(state, letter) >= threshold
    )


CONTROLS = {
    "rotated_grades": (BASE | {"east": 2, "north": 1}, "ACD"),
}


def profile(state: dict[str, int], field: str) -> Plate:
    plate = Plate(f"{field.title()} bed witness")
    sx, sy = -5.5, -2.95
    scale = 0.87
    face = Axis("z", "y", sy, -6.1, scale, 8)
    face.draw(plate)
    for i in range(8):
        y = sy + i * scale
        plate.strip((sx, y), (3.6, y), (133, 137, 128), width=0.035, z=0.2)
    for i in range(6):
        x = sx + i * scale
        plate.strip((x, sy), (x, 3.3), (133, 137, 128), width=0.035, z=0.199)
    start, end = (sx, sy), (sx + scale, sy + state[field] * scale)
    extension = 2.55
    rise = extension * state[field]
    plate.strip(start, (sx + extension, sy + rise), (144, 103, 58), width=0.26, z=0.23)
    plate.rect((sx + 2.15, -3.02), (4.83, 0.32), (93, 109, 110), depth=0.16, z=0.21)
    plate.disk(start, 0.14, (165, 103, 52), z=0.32)
    face.read(plate, field, state[field], end[0], BRASS, z=0.34)
    plate.label((4.8, 3.26), field.upper(), size=0.42)
    return plate


def footprint(state: dict[str, int]) -> Plate:
    plate = Plate("Four sealed bed enclosures")
    hx, hy, pitch = -5.76, -2.78, 1.20
    x_grid = Axis("X", "x", hx, -3.6, pitch, 7)
    y_grid = Axis("Y", "y", hy, -6.55, pitch, 5)
    x_grid.draw(plate)
    y_grid.draw(plate)
    for i in range(7):
        x = hx + i * pitch
        plate.strip((x, hy), (x, hy + 5 * pitch), (128, 135, 129), width=0.04, z=0.172)
    for i in range(6):
        y = hy + i * pitch
        plate.strip((hx, y), (hx + 7 * pitch, y), (128, 135, 129), width=0.04, z=0.173)
    for i, letter in enumerate("ABCD"):
        lo, hi, bottom, top = (
            state[f"{letter}{side}"] for side in ("x0", "x1", "y0", "y1")
        )
        x0, x1 = hx + pitch * lo, hx + pitch * hi
        y0, y1 = hy + pitch * bottom, hy + pitch * top
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        color = PAINT[i]
        plate.rect((x, y), (x1 - x0 - 0.10, y1 - y0 - 0.10), color, depth=0.08, z=0.18)
        for dx in (x0, x1):
            plate.rect((dx, y), (0.095, y1 - y0), (95, 101, 99), depth=0.38, z=0.33)
        for dy in (y0, y1):
            plate.rect((x, dy), (x1 - x0, 0.095), (103, 108, 102), depth=0.37, z=0.337)
        y_offset = 0.10 if i % 2 == 0 else -0.10
        x_offset = 0.13 if i % 2 == 0 else -0.13
        for suffix, xx, yy in (("0", lo, bottom), ("1", hi, top)):
            mk = f"{letter}corner{suffix}"
            plate.stud(
                mk, (hx + pitch * xx, hy + pitch * yy), color, z=0.57, radius=0.115
            )
            x_grid.read(
                plate,
                f"{letter}x{suffix}",
                xx,
                hy + pitch * yy + y_offset,
                color,
                marker=mk,
            )
            y_grid.read(
                plate,
                f"{letter}y{suffix}",
                yy,
                hx + pitch * xx + x_offset,
                color,
                marker=mk,
            )
        plate.label((x, y), letter, size=0.51)
    return plate


def gauge(state: dict[str, int]) -> Plate:
    plate = Plate("Horizon gauge and transparent tank")
    y, pitch = -3.32, 0.83
    a = Axis("held", "y", y, -5.79, pitch, 8)
    b = Axis("tank", "y", y, 1.88, pitch, 8)
    a.draw(plate, z=0.36)
    b.draw(plate, z=0.36)
    plate.rect((-4.1, 0.11), (2.31, 7.35), (120, 125, 123), depth=0.16, z=0.15)
    level = y + pitch * state["held"]
    height = state["tank"] * pitch
    plate.strip((-5.15, level), (-2.93, level), INK, width=0.13, z=0.285)
    a.read(plate, "held", state["held"], -3.1, BRASS, z=0.36)
    plate.rect(
        (3.4, y + height / 2), (pitch, height), (58, 132, 155), depth=0.40, z=0.23
    )
    plate.strip(
        (3.4 - pitch / 2, y + height),
        (3.4 + pitch / 2, y + height),
        INK,
        width=0.10,
        z=0.46,
    )
    b.read(plate, "tank", state["tank"], 3.4, BRASS, z=0.50)
    plate.rect((5.3, 0.72), (pitch, pitch), (58, 132, 155), depth=0.13, z=0.20)
    plate.label((5.3, -0.30), "1 × 1", size=0.37)
    plate.label((-3.92, -4.0), "HELD LINE", size=0.38)
    plate.label((3.37, -4.0), "TANK SIDE", size=0.38)
    return plate


def spare() -> Plate:
    plate = Plate("Offcut rain gauge storage")
    plate.rect((0, 0), (7.47, 4.06), (113, 123, 119), depth=0.26, z=0.26)
    for x in (-2, 2):
        plate.rect((x, 0), (3.15, 3.14), (75, 112, 124), depth=0.25, z=0.39)
    plate.rect((0, 0), (0.31, 3.38), (155, 139, 102), depth=0.58, z=0.45)
    plate.label((0, -3.19), "DOUBLE-CHAMBER SPARE", size=0.45)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [
            profile(state, "east"),
            profile(state, "north"),
            footprint(state),
            gauge(state),
            spare(),
        ]

    return layout(NAMES, worlds, plates, answer)
