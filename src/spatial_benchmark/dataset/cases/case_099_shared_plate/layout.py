"""Finite cart occupancy at an indexed crossing plate."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    ORIGIN,
    PAINT,
    UNIT,
    Plate,
    layout,
)

CASE_ID = "shared_plate"
TITLE = "Shared plate crossing"
QUESTION = (
    "Which trigger settings keep the two carts from occupying the central plate at the "
    "same time? Each cart starts at its colored dot and keeps the speed from its one-tick "
    "test. The trigger rack uses the same clock ticks. Any part of a cart counts. Select "
    "all that apply. One or more choices may be correct."
)
OPTIONS = {letter: f"Setting {letter}" for letter in "ABCD"}
QUERY = "disjoint_cart_occupancy_from_observed_triggers"
NAMES = (
    "distance_r",
    "distance_b",
    "half_plate",
    "speed_r",
    "speed_b",
    "half_r",
    "half_b",
    *(f"{color}{option}" for option in "ABCD" for color in "rb"),
)
BASE = dict(zip(NAMES, (8, 5, 1, 2, 1, 1, 1, 2, 2, 0, 3, 6, 7, 4, 1), strict=True))
TWIN = BASE | {"bB": 1, "bC": 9}


def answer(state: dict[str, int]) -> str:
    passed = []
    for setting in "ABCD":
        bounds = []
        for color in "rb":
            center = state[f"distance_{color}"]
            margin = state["half_plate"] + state[f"half_{color}"]
            speed = state[f"speed_{color}"]
            time = state[f"{color}{setting}"]
            bounds.append(
                tuple(
                    time + Fraction(center + sign * margin, speed) for sign in (-1, 1)
                )
            )
        a, b = bounds
        if a[1] < b[0] or b[1] < a[0]:
            passed.append(setting)
    return "".join(passed)


CONTROLS = {
    "faster_red": (BASE | {"speed_r": 3}, "BC"),
    "faster_blue": (BASE | {"speed_b": 2}, "D"),
}


def ruler(
    plate: Plate,
    name: str,
    fixed: float,
    start: float,
    pitch: float,
    count: int,
    *,
    axis: str = "x",
) -> None:
    def point(x: float, y: float) -> tuple[float, float]:
        return (x, y) if axis == "x" else (y, x)

    for i in range(count + 1):
        x = start + pitch * i
        plate.strip(
            point(x, fixed - 0.21), point(x, fixed + 0.14), INK, width=0.035, z=0.236
        )
    plate.stud(name + "lo", point(start, fixed), ORIGIN, z=0.31)
    plate.stud(name + "hi", point(start + count * pitch, fixed), UNIT, z=0.31)


def crossing(state: dict[str, int]) -> Plate:
    plate = Plate("Central plate, guide tracks and two start dots")
    pitch = 0.78
    x0, y0 = -2.1, -2.35
    plate.rect((0, y0), (14, 1.64), (117, 120, 122), depth=0.14, z=0.14)
    plate.rect((x0, 0), (1.64, 7.75), (117, 120, 122), depth=0.16, z=0.145)
    side = state["half_plate"] * pitch
    plate.rect((x0, y0), (2 * side, 2 * side), (199, 151, 64), depth=0.10, z=0.21)
    for i in (-1, 1):
        plate.strip(
            (x0 + i * 0.42, -3.75),
            (x0 + i * 0.42, 3.75),
            (161, 166, 170),
            width=0.065,
            z=0.239,
        )
        plate.strip(
            (-6.8, y0 + i * 0.42),
            (6.8, y0 + i * 0.42),
            (161, 166, 170),
            width=0.065,
            z=0.241,
        )
    xr = x0 + state["distance_r"] * pitch
    yb = y0 + state["distance_b"] * pitch
    plate.stud("red_start", (xr, y0), PAINT[2], radius=0.18, z=0.33)
    for offset in (-0.37, 0.37):
        plate.strip((xr - 0.55, y0), (xr, y0 + offset), PAINT[2], width=0.08, z=0.28)
    plate.stud("blue_start", (x0, yb), PAINT[1], radius=0.18, z=0.33)
    for offset in (-0.37, 0.37):
        plate.strip((x0, yb - 0.55), (x0 + offset, yb), PAINT[1], width=0.08, z=0.28)
    plate.stud("plate_edge", (x0 + side, y0 + side), BRASS, radius=0.085, z=0.31)
    ruler(plate, "r", y0 - 1.22, x0, pitch, 10)
    ruler(plate, "b", x0 - 1.28, y0, pitch, 7, axis="y")
    plate.measuring(
        "distance_r",
        "red_start",
        "rlo",
        "rhi",
        axis="x",
        units=10,
        value=state["distance_r"],
    )
    plate.measuring(
        "distance_b",
        "blue_start",
        "blo",
        "bhi",
        axis="y",
        units=7,
        value=state["distance_b"],
    )
    plate.measuring(
        "half_plate",
        "plate_edge",
        "rlo",
        "rhi",
        axis="x",
        units=10,
        value=state["half_plate"],
    )
    return plate


def snapshots(state: dict[str, int], color: str) -> Plate:
    plate = Plate("Paired cart test exposures")
    x0, pitch = -4.8, 0.89
    paint = PAINT[2] if color == "r" else PAINT[1]
    for elapsed in (0, 1):
        y = 2.02 - elapsed * 3.44
        x = x0 + elapsed * state[f"speed_{color}"] * pitch
        length = state[f"half_{color}"] * pitch
        plate.rect((0, y), (13.8, 1.78), (130, 138, 144), z=0.17)
        for delta in (-0.38, 0.38):
            plate.strip(
                (-6.75, y + delta),
                (6.75, y + delta),
                (177, 182, 186),
                width=0.075,
                z=0.232,
            )
        for dy in (-0.51, 0.51):
            for dx in (-0.59, 0.59):
                plate.rect((x + dx, y + dy), (0.38, 0.33), INK, depth=0.14, z=0.28)
        plate.rect((x, y), (2 * length, 1.06), paint, depth=0.27, z=0.32)
        plate.stud(f"center{elapsed}", (x, y), BRASS, radius=0.11, z=0.49)
        if elapsed == 0:
            plate.stud("end", (x + length, y), (61, 198, 120), radius=0.085, z=0.48)
        plate.label((-7.15, y), str(elapsed), size=0.47)
    ruler(plate, "ticks", -2.89, x0, pitch, 11)
    plate.measuring(
        f"speed_{color}",
        "center1",
        "tickslo",
        "tickshi",
        axis="x",
        units=11,
        value=state[f"speed_{color}"],
    )
    plate.measuring(
        f"half_{color}",
        "end",
        "tickslo",
        "tickshi",
        axis="x",
        units=11,
        value=state[f"half_{color}"],
    )
    return plate


def trigger(state: dict[str, int]) -> Plate:
    plate = Plate("Four trial trigger racks")
    x0, pitch = -5.8, 1.10
    for i, option in enumerate("ABCD"):
        y = 3.02 - 1.96 * i
        plate.rect((0, y), (13.8, 1.43), (141, 145, 142), depth=0.12, z=0.14)
        ruler(plate, option, y - 0.54, x0, pitch, 10)
        for color, offset, paint in (("r", 0.35, PAINT[2]), ("b", -0.04, PAINT[1])):
            key = color + option
            plate.stud(
                key, (x0 + state[key] * pitch, y + offset), paint, radius=0.14, z=0.32
            )
            plate.measuring(
                key,
                key,
                option + "lo",
                option + "hi",
                axis="x",
                units=10,
                value=state[key],
            )
        plate.label((-7.2, y), option, size=0.49)
    plate.label((0.0, -4.0), "EARLY  >  LATE", size=0.33)
    return plate


def spare() -> Plate:
    plate = Plate("Spare cart on the spur")
    plate.rect((0, 0), (10.8, 2.8), (122, 132, 131), z=0.14)
    for dx in (-1.08, 1.08):
        for dy in (-0.81, 0.81):
            plate.rect((dx, dy), (0.62, 0.52), INK, z=0.25, depth=0.16)
    plate.rect((0, 0), (3.62, 1.89), PAINT[1], z=0.31, depth=0.41)
    plate.rect((-2.19, 0), (1.05, 0.79), BRASS, z=0.33)
    plate.rect((-2.22, 0), (0.52, 0.45), INK, z=0.41)
    plate.label((0, -2.06), "SPARE", size=0.64)
    return plate


def plates(state: dict[str, int]) -> list[Plate]:
    return [
        crossing(state),
        snapshots(state, "r"),
        snapshots(state, "b"),
        trigger(state),
        spare(),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)
