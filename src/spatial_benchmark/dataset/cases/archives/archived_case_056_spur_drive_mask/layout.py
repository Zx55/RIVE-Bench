"""Compound spur drive and oppositely viewed keyed rotary cover."""

from math import asin, atan2, hypot, pi, sin, cos, sqrt

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    RADIUS_PX,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    TEAL,
    VIOLET,
    arrow,
    gear,
    offcut,
    rail,
    tag,
)

CASE_ID = "spur_drive_mask"
TITLE = "Compound spur drive and guard mask"
QUERY = "compound_drive_opposite_end_aperture_alignment"
QUESTION = (
    "Turn the handwheel to the marked stop. Looking straight along the axle, through "
    "which ports can you see past the guard? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Port {letter}" for letter in "ABCD"}
NAMES = (
    "travel",
    "small",
    "large",
    "driver",
    "output",
    "flip",
    "s1",
    "s2",
    "s3",
    *"ABCD",
)
BASE = dict(zip(NAMES, (4, 12, 18, 18, 24, 1, 0, 2, 5, 2, 0, 5, 6), strict=True))
TWIN = BASE | {"A": 3, "D": 4}
CONTROLS = {
    "same_end_index": (BASE | {"flip": 0}, "A"),
    "stationary_mask": (BASE | {"travel": 0}, "ABC"),
    "different_input_pair": (BASE | {"large": 12}, "AC"),
    "different_output_pair": (BASE | {"output": 16}, "AC"),
    "different_stop": (BASE | {"travel": 6}, "AC"),
}


def answer(s: dict[str, int]) -> str:
    phase = s["travel"] * s["small"] * s["driver"] * (1 - 2 * s["flip"])
    pitch = s["large"] * s["output"]
    return "".join(
        letter
        for letter in "ABCD"
        if any(
            ((s[letter] - s[key]) * pitch - phase) % (8 * pitch) == 0
            for key in ("s1", "s2", "s3")
        )
    )


def angular_index(shot: Record, key: str) -> int:
    """Read a clockwise sector around the visible shaft and zero mark."""
    markers = shot["markers"]
    x, y = markers["shaft"][0]
    px, py = markers[key][0]
    zx, zy = markers["zero"][0]
    angle = atan2(px - x, y - py) - atan2(zx - x, y - zy)
    sector = round(angle / (pi / 4))
    error = 2 * sqrt(2) * RADIUS_PX
    allowance = asin(error / hypot(px - x, py - y)) + asin(
        error / hypot(zx - x, zy - y)
    )
    if abs(angle - sector * pi / 4) + allowance >= pi / 8:
        raise ValueError(f"The angular index of {key} overlaps another sector.")
    return sector % 8


def read_angles(_plates: list[Record], observations: Record) -> dict[str, int]:
    return {
        key: angular_index(observations[str(view)], key)
        for view, keys in (
            (1, ("travel",)),
            (3, ("s1", "s2", "s3")),
            (4, tuple("ABCD")),
        )
        for key in keys
    }


def face_point(
    index: float, cx: float, cy: float, radius: float
) -> tuple[float, float]:
    angle = -index * pi / 4
    return (cx + radius * sin(-angle), cy + radius * cos(angle))


def face(
    plate: Plate,
    center: tuple[float, float],
    radius: float,
    color: tuple[int, int, int],
) -> None:
    cx, cy = center
    plate.disk(center, radius, color, z=0.28)
    plate.stud("shaft", center, BLACK, radius=0.17, z=0.44)
    zero = face_point(0, cx, cy, radius + 0.16)
    plate.stud("zero", zero, BRASS, radius=0.12, z=0.46)
    for pos in range(8):
        inner = face_point(pos, cx, cy, radius * 0.89)
        outer = face_point(pos, cx, cy, radius * 0.98)
        plate.strip(inner, outer, CREAM, width=0.085, z=0.38)
        tag(plate, face_point(pos, cx, cy, radius * 0.84), str(pos), size=0.29, z=0.48)


def handle(s: dict[str, int]) -> Plate:
    plate = Plate("Handwheel near end and indexed stops", 15, 10)
    cx, cy = (-2.75, 0.20)
    face(plate, (cx, cy), 3.05, BLUE)
    old = face_point(0, cx, cy, 2.15)
    new = face_point(s["travel"], cx, cy, 2.15)
    plate.strip((cx, cy), old, ALLOY, width=0.34, z=0.35)
    plate.disk(old, 0.21, TEAL, z=0.39)
    plate.stud("travel", new, RED, radius=0.19, z=0.46)
    for i in range(9):
        first = face_point(i / 8, cx, cy, 3.36)
        second = face_point((i + 1) / 8, cx, cy, 3.36)
        plate.strip(first, second, BRASS, width=0.07, z=0.43)
    arrow(
        plate,
        face_point(8 / 8, cx, cy, 3.36),
        face_point(9 / 8, cx, cy, 3.36),
        BRASS,
        z=0.45,
    )
    tag(plate, (3.9, 2.04), "BLUE HANDWHEEL END", size=0.46)
    tag(plate, (3.9, 0.76), "TEAL START / RED STOP", size=0.36)
    tag(plate, (3.9, -0.28), "TURN CLOCKWISE", size=0.38)
    return plate


def train(s: dict[str, int]) -> Plate:
    plate = Plate("Two spur pairs linked by the same intermediate axle", 17, 10)
    center = (-6.1, 2.15)
    stage_one = (0.112 * s["small"], 0.112 * s["large"])
    stage_two = (0.074 * s["driver"], 0.074 * s["output"])
    large = (center[0] + sum(stage_one), center[1])
    driver = (large[0] + stage_one[1] + stage_two[0] + 0.22, center[1])
    output = (driver[0] + sum(stage_two), center[1])
    gear(plate, center, s["small"], stage_one[0], color=BLUE, keyed=True)
    gear(plate, large, s["large"], stage_one[1], color=IRON, keyed=True)
    gear(plate, driver, s["driver"], stage_two[0], color=IRON, keyed=True)
    gear(plate, output, s["output"], stage_two[1], color=RED, keyed=True)
    plate.strip(large, driver, BRASS, width=0.19, z=0.34)
    tag(plate, ((large[0] + driver[0]) / 2, 4.60), "KEYED COMMON AXLE", size=0.41)
    tag(plate, (center[0], 0.54), "HANDWHEEL", size=0.31)
    tag(plate, (output[0], 0.12), "GUARD", size=0.31)
    items = (
        ("small", -0.35, BLUE),
        ("large", -1.51, IRON),
        ("driver", -2.67, IRON),
        ("output", -3.83, RED),
    )
    for field, y, color in items:
        rail(
            plate,
            field,
            y,
            ((field, s[field], color),),
            label=field.upper() + f"  {s[field]} TEETH",
            start=-2.7,
            pitch=0.32,
            count=28,
        )
    return plate


def guard(s: dict[str, int]) -> Plate:
    plate = Plate("Far-end mask with three machined apertures", 16, 10)
    face(plate, (-3.8, 0.65), 3.44, RED)
    for field in ("s1", "s2", "s3"):
        plate.stud(
            field, face_point(s[field], -3.8, 0.65, 2.46), BLACK, radius=0.28, z=0.46
        )
    tag(plate, (2.45, 2.90), "RED GUARD END", size=0.45)
    tag(plate, (2.45, 1.77), "SAME BRASS ZERO", size=0.36)
    rail(
        plate,
        "side",
        -1.55,
        (("flip", s["flip"], VIOLET),),
        label="",
        start=0.12,
        pitch=2.8,
        count=1,
    )
    tag(plate, (0.12, -2.42), "HANDWHEEL SIDE", size=0.29)
    tag(plate, (2.92, -2.42), "GUARD SIDE", size=0.29)
    return plate


def ports(s: dict[str, int]) -> Plate:
    plate = Plate("Fixed port cover viewed from the guard end", 17, 11)
    face(plate, (-3.45, 0.55), 3.44, ALLOY)
    cx, cy = (-3.45, 0.55)
    for index, letter in enumerate("ABCD"):
        point = face_point(s[letter], cx, cy, 2.46)
        plate.disk(point, 0.30, BLACK, z=0.39)
        plate.stud(letter, point, COLORS[index], radius=0.15, z=0.46)
        tag(plate, face_point(s[letter], cx, cy, 1.91), letter, size=0.44, z=0.44)
    tag(plate, (3.61, 1.42), "FIXED PORT COVER", size=0.45)
    tag(plate, (3.61, 0.39), "VIEW FROM GUARD END", size=0.36)
    tag(plate, (3.61, -0.66), "SAME BRASS ZERO", size=0.36)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            handle(worlds[v]),
            train(worlds[v]),
            guard(worlds[v]),
            ports(worlds[v]),
            offcut("Capped shaft of the disconnected drive", "gear_cover", color=RED),
        ],
        answer,
    )
