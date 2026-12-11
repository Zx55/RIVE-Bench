"""A café serving rail rotates on a fitted quarter-slot over the terrace."""

from itertools import product
from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.service_scene import Space, make_layout
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "cafe_serving_rail_plant_clearance"
QUERY = "finite_yaw_capsule_clearance"
TITLE = "Café terrace folding serving rail"
QUESTION = (
    "Turn the fitted serving rail from its keyed home position through the allowed quarter turn. "
    "Put the round planter and its stand at each marked spot in turn. At which spots does the "
    "planter stay clear of the rail throughout the turn? Select all that apply."
)
OPTIONS = {k: f"Spot {k}" for k in "ABCD"}
SOURCE = (1, 2, 4)
RELEASE = (1, 2, 3, 4)
FIELDS = tuple(
    [f"{part}{key}" for key in OPTIONS for part in ("quadrant", "arc", "home", "stop")]
    + ["vertical"]
)
POTS = ((1020, 128), (720, 820), (680, -820), (1350, 1350))
WORLD = {"base": 1, "twin": -1}
RAIL_R = 80
POT_R = 190
LENGTH = 1300
RAIL_Z = (880, 1050)
POT_Z = (720, 1160)
BRASS = (193, 145, 70)
DARK = (66, 83, 77)
GREY = (113, 129, 119)
TEAL = (68, 194, 198)
BERRY = (245, 98, 104)
YELLOW = (235, 192, 56)
GREEN = (114, 140, 110)
VERTICAL_ERROR_MM = 18


def project(x: int, y: int, length: int, radius: int) -> tuple[int, ...]:
    end_x = max(0, min(x, length))
    end_y = max(0, min(y, length))
    return (
        min(x, y),
        x * x + y * y - (length + radius) ** 2,
        (x - end_x) ** 2 + y * y - radius * radius,
        x * x + (y - end_y) ** 2 - radius * radius,
    )


def measurements(sense: int, length: int = LENGTH) -> dict[str, int]:
    projected = [
        value
        for x, y in POTS
        for value in project(x, sense * y, length, RAIL_R + POT_R)
    ]
    return dict(
        zip(
            FIELDS,
            [*projected, min(RAIL_Z[1], POT_Z[1]) - max(RAIL_Z[0], POT_Z[0])],
            strict=True,
        )
    )


def verdict(m: dict[str, int]) -> str:
    good = []
    for k in OPTIONS:
        quadrant, outer, home, stop = (
            m[p + k] for p in ("quadrant", "arc", "home", "stop")
        )
        if m["vertical"] <= 0 or (
            outer > 0 if quadrant >= 0 else home > 0 and stop > 0
        ):
            good.append(k)
    return "".join(good)


def slot(s: Space, sense: int) -> tuple[str, ...]:
    for radius in (0.238, 0.327):
        for index in range(15):
            a = sense * index * pi / 30
            b = sense * (index + 1) * pi / 30
            s.beam(
                (radius * cos(a), radius * sin(a), 0.748),
                (radius * cos(b), radius * sin(b), 0.748),
                0.031,
                BRASS,
                "Quarter slot guard",
            )
    for theta in (0, sense * pi / 2):
        s.beam(
            (0.224 * cos(theta), 0.224 * sin(theta), 0.748),
            (0.344 * cos(theta), 0.344 * sin(theta), 0.748),
            0.034,
            BRASS,
            "Physical slot end",
        )
    s.cylinder((0.278, 0, 0.701), 0.024, 0.12, DARK, "Stud on turning rail")
    s.mark("pinStop", (0, 0.281 * sense, 0.722), YELLOW, 0.024)
    s.mark("underO", (-0.125, -0.158, 0.714), BERRY, 0.024)
    s.mark("underY", (-0.125, 0.158, 0.714), TEAL, 0.024)
    s.mark("underX", (0.153, -0.158, 0.714), TEAL, 0.024)
    return ("pinStop", "underO", "underY", "underX")


def terrace(m: dict[str, int]) -> Space:
    sense = 1 if m["quadrantB"] > 0 else -1
    s = Space()
    s.floor((0.65, 0.25), (7, 6.4), color=(174, 157, 144))
    for index in range(-6, 8):
        length = index * 0.42
        s.box(
            (length, 0.25, 0.002),
            (0.012, 6.35, 0.004),
            (143, 132, 123),
            "Terrace joint",
        )
        s.box(
            (0.67, length, 0.004),
            (6.94, 0.011, 0.003),
            (140, 131, 119),
            "Terrace joint",
        )
    s.box((-1.28, 1.18, 1.29), (0.30, 5.72, 2.55), (163, 143, 120), "Café wall")
    s.box((-1.101, 1.75, 1.70), (0.042, 3.1, 0.99), (92, 130, 130), "Café window")
    for y in (-1.75, 0.18, 2.37):
        s.box((-1.075, y, 1.71), (0.051, 0.066, 1.03), (116, 94, 73), "Window sash")
    s.box((-0.63, 0, 0.93), (1.17, 1.31, 0.14), (156, 118, 80), "Service counter")
    for y in (-0.41, 0.41):
        s.box((-0.67, y, 0.46), (0.15, 0.14, 0.91), DARK, "Table leg")
    s.cylinder((0, 0, 0.802), 0.355, 0.11, GREY, "Pivot plate")
    underground = slot(s, sense)
    for x in (0, LENGTH / 1000):
        s.cylinder(
            (x, 0, 0.965), RAIL_R / 1000, 0.170, (85, 114, 115), "Rail rounded end"
        )
    s.box((0.65, 0, 0.965), (1.30, 0.160, 0.170), (85, 114, 115), "Serving rail body")
    s.box(
        (1.13, 0, 1.049),
        (0.24, 0.164, 0.017),
        (172, 142, 95),
        "Fitted detachable edge shoe",
    )
    s.mark("pivot", (0, 0, 1.06), BERRY, 0.043)
    s.mark("cap", (1.30, 0, 1.06), TEAL, 0.043)
    s.mark("railNear", (0.65, -0.080, 1.06), TEAL, 0.032)
    s.mark("railFar", (0.65, 0.080, 1.06), TEAL, 0.032)
    for k, (x, y) in {
        "frameO": (0.42, -1.20),
        "frameX": (1.42, -1.20),
        "frameY": (0.42, -0.20),
    }.items():
        s.mark(k, (x, y, 0.023), TEAL, 0.041)
    for letter, (x, y) in zip(OPTIONS, POTS, strict=True):
        s.mark(letter, (x / 1000, y / 1000, 0.024), YELLOW, 0.042)
        s.label(letter, (x / 1000 + 0.084, y / 1000 + 0.085, 0.024), 0.105)
    # A reference stand holds the one movable planter before testing.
    plant_x, plant_y = 2.17, -0.32
    s.cylinder((plant_x, plant_y, 0.39), 0.127, 0.75, DARK, "Portable planter stand")
    s.cylinder(
        (plant_x, plant_y, 0.716), 0.244, 0.024, (135, 104, 71), "Stand platform"
    )
    s.cylinder((plant_x, plant_y, 0.94), POT_R / 1000, 0.44, GREEN, "Round planter")
    s.cylinder((plant_x, plant_y, 1.163), 0.169, 0.011, (84, 68, 47), "Planter soil")
    for dx, dy, h in (
        (0.08, 0, 0.32),
        (-0.09, 0.065, 0.26),
        (0.03, -0.08, 0.18),
        (0, 0.09, 0.22),
        (0.0, 0, 0.43),
    ):
        s.beam(
            (plant_x, plant_y, 1.11),
            (plant_x + dx, plant_y + dy, 1.16 + h),
            0.025,
            (98, 140, 77),
            "Plant stems",
        )
    for name, dx, z in (
        ("potLo", -0.19, 0.72),
        ("potHi", 0.19, 1.16),
        ("railLow", -1.15, 0.88),
        ("railHigh", -1.15, 1.05),
        ("scale0", -0.63, 0.30),
        ("scale1", -0.63, 1.30),
    ):
        x = plant_x + dx
        y = -0.081 if name.startswith("rail") else -0.526
        if name.startswith("pot"):
            s.beam((x, plant_y, z), (x, y, z), 0.022, GREY, "Caliper finger")
        s.mark(name, (x, y, z), YELLOW, 0.030, face="front")
    s.box((1.54, -0.49, 0.81), (0.065, 0.045, 1.12), (147, 125, 93), "Length standard")
    s.label("1 m", (1.46, -0.54, 0.78), 0.103, face="front")
    s.box((0.71, 2.54, 0.75), (2.02, 0.715, 0.11), (135, 101, 65), "Waiting bench")
    for x, y in product((-0.12, 1.50), (2.26, 2.82)):
        s.box((x, y, 0.36), (0.082, 0.081, 0.72), DARK, "Bench feet")
    s.clutter((1.58, 2.44, 0.92), (114, 134, 113), (0.76, 0.55, 0.26))
    s.clutter((2.90, -1.6, 0.33), (123, 102, 78), (0.55, 0.54, 0.66))
    s.clutter((-1.60, 1.70, 0.21), (122, 137, 105), (0.55, 0.50, 0.42))
    s.clutter((2.70, 1.93, 0.41), (151, 117, 87), (0.81, 0.95, 0.82))
    s.shot((0, 0, 0.26), (0, 0, 1.4), 0.84, *underground, height_pixels=930)
    s.shot(
        (0.84, 0.0, 12),
        (0.84, 0.0, 0),
        3.35,
        "frameO",
        "frameX",
        "frameY",
        "pivot",
        "cap",
        "railNear",
        "railFar",
        *OPTIONS,
        height_pixels=1010,
    )
    s.shot((3.2, 4.1, 1.55), (0.9, 2.6, 0.58), 3.72)
    s.shot(
        (1.29, -4.4, 0.83),
        (1.29, 0, 0.83),
        3.18,
        "potLo",
        "potHi",
        "railLow",
        "railHigh",
        "scale0",
        "scale1",
    )
    return s


def layout() -> Record:
    return make_layout(
        FIELDS, {k: measurements(v) for k, v in WORLD.items()}, terrace, verdict
    )
