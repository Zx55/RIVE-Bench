"""Stopped drawer flange and four fixed keyed insertion clips."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    WOOD,
    arrow,
    rail,
    tag,
)

CASE_ID = "drawer_front_catch"
TITLE = "Captive drawer front catch"
QUERY = "remaining_open_notch_full_clip_jaw_end_fit"
QUESTION = (
    "Which clip jaws clear both gates at the drawer stop? Center each jaw laterally "
    "at the front gate at its marked height. Keep its orientation fixed and apply "
    "the guide shift only once it is fully past the front gate. Select all that apply."
)
OPTIONS = {k: f"Clip {k}" for k in "ABCD"}
NAMES = (
    "low",
    "high",
    "width",
    *(k + "w" for k in "ABCD"),
    *(k + "e" for k in "ABCD"),
    *(k + "y" for k in "ABCD"),
    "rearLo",
    "rearHi",
    *(k + "shift" for k in "ABCD"),
)
BASE = dict(
    zip(
        NAMES,
        (3, 9, 6, 2, 4, 5, 4, 1, 1, 1, 1, 3, 6, 9, 6, -3, 3, 0, 2, 0, 0),
        strict=True,
    )
)
TWIN = BASE | {"rearLo": -1, "rearHi": 5}
CONTROLS = {
    "shifted_rear_gate": (TWIN, "B"),
    "lower_catch_flange": (BASE | {"low": 1}, "AD"),
    "straight_b_guide": (BASE | {"Bshift": 0}, "BD"),
    "shorter_b_jaw": (BASE | {"Bw": 1}, "BD"),
    "higher_a_setting": (BASE | {"Ay": 6}, "AD"),
}


def answer(s: dict[str, int]) -> str:
    return "".join(
        k
        for k in "ABCD"
        if s["low"] < s[k + "y"] - s[k + "e"]
        and s[k + "y"] + s[k + "e"] < s["high"]
        and s[k + "w"] < s["width"]
        and 2 * s["rearLo"] < 2 * s[k + "shift"] - s[k + "w"]
        and 2 * s[k + "shift"] + s[k + "w"] < 2 * s["rearHi"]
    )


def side(s: dict[str, int]) -> Plate:
    plate = Plate("Exposed end-stop notch in a section of the side panel", 17, 11)
    x0, y0 = -5.43, -3.87
    p = 0.60
    low, high = (y0 + p * s[k] for k in ("low", "high"))
    plate.rect((x0 + 2.45, y0 + 4.1), (4.90, 8.2), WOOD, depth=0.32, z=0.21)
    for a, b, color in ((y0, low, IRON), (high, 4.33, ALLOY)):
        plate.rect((x0 + 1.45, (a + b) / 2), (2.90, b - a), color, depth=0.39, z=0.38)
    plate.rect(
        (x0 - 0.57, (low + high) / 2),
        (0.33, high - low),
        TEAL_FINISH,
        depth=0.23,
        z=0.31,
    )
    ya = Axis("opening", "y", y0, -6.56, p, 13)
    ya.draw(plate, z=0.37)
    for name, color, my in (("low", RED, low), ("high", BLUE, high)):
        arrow(plate, (x0 + 4.36, my), (x0 + 0.14, my), color, z=0.64)
        ya.read(plate, name, s[name], x0 + 0.32, color, z=0.68)
    rail(
        plate,
        "width",
        -2.57,
        (("width", s["width"], BRASS),),
        label="",
        start=0.24,
        pitch=0.78,
        count=9,
    )
    gap_left = 0.24
    gap_right = gap_left + 0.78 * s["width"]
    for x in (gap_left - 0.22, gap_right + 0.22):
        plate.rect((x, -0.18), (0.44, 1.58), IRON, depth=0.34, z=0.24)
    plate.strip((gap_left, -1.09), (gap_right, -1.09), BRASS, width=0.09, z=0.32)
    tag(plate, (3.30, 1.03), "CLEAR NOTCH WIDTH", size=0.42)
    tag(plate, (0.24, -3.32), "0", size=0.35)
    tag(plate, (1.02, -3.32), "1", size=0.35)
    tag(plate, (-0.79, 4.65), "DRAWER AT STOP", size=0.49)
    return plate


TEAL_FINISH = (85, 145, 139)


def jaws(s: dict[str, int]) -> Plate:
    plate = Plate("Four jaws viewed in their keyed clip holders", 17, 11)
    for i, k in enumerate("ABCD"):
        y = 3.62 - 2.34 * i
        color = COLORS[i]
        w, e = s[k + "w"], s[k + "e"]
        x0 = -4.49
        plate.rect(
            (x0 + 0.44 * w, y + 0.51), (0.88 * w, 0.78 * e), color, depth=0.26, z=0.23
        )
        plate.rect((x0, y + 0.51), (0.60, 0.89), IRON, depth=0.33, z=0.30)
        plate.strip(
            (x0 + 0.17, y + 0.51), (x0 + 0.88 * w, y + 0.51), CREAM, width=0.08, z=0.39
        )
        rail(
            plate, k, y, ((k + "w", w, color),), label=k, start=x0, pitch=0.88, count=8
        )
        rail(
            plate,
            k + "env",
            y - 0.05,
            ((k + "e", e, RED),),
            label="",
            start=3.46,
            pitch=0.91,
            count=3,
        )
    tag(plate, (-2.20, 4.86), "FULL JAW WIDTH", size=0.37)
    tag(plate, (4.93, 4.68), "TIP HALF-HEIGHT", size=0.37)
    return plate


def holes(s: dict[str, int]) -> Plate:
    plate = Plate("Four independent clip slots in the stationary notch front", 17, 11)
    x0 = -5.86
    y0 = -3.55
    pitch = 0.60
    for i, k in enumerate("ABCD"):
        x = x0 + i * 3.62
        val = s[k + "y"]
        plate.rect((x + 0.2, 0.41), (2.02, 8.10), WOOD, depth=0.35, z=0.20)
        plate.strip((x, -3.51), (x, 4.25), BLACK, width=0.120, z=0.42)
        a = Axis(k, "y", y0, x + 0.61, pitch, 13)
        a.draw(plate, z=0.48)
        a.read(plate, k + "y", val, x, COLORS[i], z=0.53, radius=0.15)
        tag(plate, (x, 4.78), k, size=0.52)
    return plate


def neighboring_handle() -> Plate:
    plate = Plate("Adjacent door pull fixed into a closed rectangular keeper", 16, 10)
    plate.rect((0.45, 0.14), (10.70, 6.27), WOOD, depth=0.43, z=0.25)
    plate.rect((-0.17, 0.63), (5.79, 2.41), IRON, depth=0.49, z=0.53)
    plate.rect((-0.17, 0.63), (5.23, 1.91), BLACK, depth=0.16, z=0.815)
    for x in (-2.31, 2.14):
        plate.disk((x, 0.63), 0.45, ALLOY, z=0.90)
        plate.disk((x, 0.63), 0.24, BLACK, z=0.93)
    plate.strip((-2.30, 0.63), (2.14, 0.63), BRASS, width=0.33, z=0.95)
    plate.rect((3.72, -1.55), (1.20, 1.06), ALLOY, depth=0.26, z=0.55)
    plate.disk((3.72, -1.55), 0.22, BLACK, z=0.71)
    return plate


def rear_gate(s: dict[str, int]) -> Plate:
    plate = Plate("Tall rear gate and signed clip guide offsets", 19, 12)
    tag(plate, (0, 5.35), "REAR GATE AND GUIDE OFFSETS / PLAN", size=0.50)
    left, pitch = -6.0, 0.82
    center = left + 6 * pitch
    span = Axis("rear", "x", left, 2.94, pitch, 14)
    span.draw(plate, z=0.42)
    for name, color in (("rearLo", RED), ("rearHi", BLUE)):
        coordinate = s[name] + 6
        span.read(plate, name, coordinate, 3.24, color, z=0.56)
        plate.measurements[name]["start"] = -6
        edge = left + coordinate * pitch
        shift = -0.25 if name == "rearLo" else 0.25
        plate.rect((edge + shift, 4.04), (0.50, 1.15), IRON, depth=0.34, z=0.43)
    tag(plate, (center, 2.42), "0", size=0.34)
    tag(plate, (5.55, 3.72), "INSTALLED GATE LIPS", size=0.37)
    for i, (k, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        y = 1.37 - 1.62 * i
        plate.rect((0, y + 0.42), (15.6, 0.89), WOOD, depth=0.18, z=0.22)
        key = k + "shift"
        offset = s[key]
        gate_x = center + pitch * offset
        path = ((center, y + 0.07), (gate_x, y + 0.38), (gate_x, y + 0.77))
        for start, end in zip(path, path[1:]):
            plate.strip(start, end, color, width=0.11, z=0.37)
        tags = Axis(key, "x", left, y - 0.24, pitch, 14)
        tags.draw(plate, z=0.30)
        tags.read(plate, key, offset + 6, y + 0.77, color, z=0.46)
        plate.measurements[key]["start"] = -6
        tag(plate, (center, y - 0.56), "0", size=0.28)
        tag(plate, (-7.43, y + 0.48), k, size=0.45)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            side(worlds[v]),
            jaws(worlds[v]),
            holes(worlds[v]),
            neighboring_handle(),
            rear_gate(worlds[v]),
        ],
        answer,
    )
