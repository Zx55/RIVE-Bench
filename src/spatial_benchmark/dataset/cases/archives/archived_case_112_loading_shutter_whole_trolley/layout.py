"""Single-wide service shutter, timed cam, and a finite trolley."""

from math import cos, pi, sin
from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "loading_shutter_whole_trolley"
TITLE = "Service-yard safety shutter"
QUERY = "full_trolley_shutter_timing"
QUESTION = (
    "The cam’s raised section holds the shutter above the trolley. The shutter and the constant-speed trolley share a start signal. Which run "
    "gets the trolley's whole length through while the shutter is above it? Choose one."
)
OPTIONS = {letter: f"Run {letter}" for letter in "ABCD"}
FIELDS = ("opened", "closed", "noseA", "noseB", "noseC", "noseD", "transit")
BASE = dict(zip(FIELDS, (6000, 12000, 4000, 7200, 10800, 13200, 2000), strict=True))
WORLDS = {"base": BASE, "twin": BASE | {"opened": 8000, "closed": 14000}}
SOURCE = (1, 2, 4)
RELEASE = (1, 2, 3, 4)
DAY = (178, 179, 157)
STEEL = (91, 117, 120)
CASE = (73, 79, 75)
YELLOW = (247, 209, 61)
RED = (239, 104, 73)
BLUE = (41, 191, 218)
MARK = (97, 229, 149)
DIAL_R = 1.25
SPEED = 600
LENGTH = 1200


def verdict(w: dict[str, int]) -> str:
    return "".join(
        k for k in OPTIONS if w["opened"] < w[f"nose{k}"] < w["closed"] - w["transit"]
    )


def wheel(
    x: float, y: float, r: float, t: float, z: float
) -> tuple[float, float, float]:
    a = 2 * pi * t / 16_000
    return (x + r * cos(a), y + r * sin(a), z)


def control_panel(
    s: Space, x: float, kind: str, events: dict[str, int]
) -> tuple[str, ...]:
    s.box((x, 0, 0.48), (3.3, 3.3, 0.93), (92, 103, 96), "Fixed equipment enclosure")
    s.cylinder((x, 0, 1.01), 1.44, 0.16, CASE, "Clock plate")
    s.cylinder((x, 0, 1.105), 1.39, 0.026, (204, 198, 170), "Printed clock dial")
    for i in range(0, 16000, 1000):
        a = wheel(x, 0, 1.29, i, 1.13)
        b = wheel(x, 0, 1.38, i, 1.13)
        s.beam(a, b, 0.025, CASE, "Engraved timing tick")
        if i % 2000 == 0:
            s.label(f"{i // 1000}", wheel(x, 0, 1.16, i, 1.131), 0.133)
    for i in (450, 850, 1250):
        p = wheel(x, 0, 1.36, i, 1.158)
        q = wheel(x, 0, 1.36, i + 400, 1.158)
        s.beam(p, q, 0.016, (111, 81, 42), "Raised rotation cue")
    s.label("NOSE ARRIVAL" if kind == "ARRIVAL" else kind, (x, 0.365, 1.136), 0.150)
    s.label("SECONDS", (x, -0.295, 1.136), 0.117)
    center_name = kind + "Center"
    zero_name = kind + "Zero"
    s.mark(center_name, (x, 0, 1.136), YELLOW, 0.063)
    s.mark(zero_name, wheel(x, 0, 1.39, 0, 1.136), YELLOW, 0.060)
    for i, (name, when) in enumerate(events.items()):
        radius = 0.94 if kind == "CAM" else 0.89
        color = (RED, BLUE)[i] if kind == "CAM" else PALETTE[i]
        s.mark(name, wheel(x, 0, radius, when, 1.135), color, 0.064)
        if kind == "ARRIVAL":
            s.beam(
                wheel(x, 0, 0.72, when, 1.119),
                wheel(x, 0, 0.99, when, 1.119),
                0.045,
                color,
                "Run clip",
            )
            s.label(name[-1], wheel(x, 0, 0.73, when, 1.139), 0.17)
    return (center_name, zero_name, *events)


def dock(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((9.5, -0.65), (25.0, 14.0), color=DAY)
    for x in range(-3, 22):
        s.box(
            (float(x), -0.65, 0.003),
            (0.017, 13.9, 0.004),
            (146, 145, 127),
            "Concrete seam",
        )
    for y in range(-7, 7):
        s.box(
            (9.5, float(y), 0.004),
            (24.9, 0.014, 0.003),
            (146, 145, 127),
            "Concrete seam",
        )
    s.box((6.5, 4.5, 1.12), (19, 0.24, 2.2), (125, 133, 119), "Workshop back wall")
    for x in (9.2, 17.0):
        s.box(
            (x, 4.33, 1.29), (3.6, 0.05, 1.35), (154, 182, 177), "High utility glazing"
        )
    for x in (0, 11, 18):
        s.clutter((x - 1.7, 3.15, 0.20), (121, 101, 77), (0.95, 0.63, 0.40))
        s.clutter((x + 2.0, -2.80, 0.3), (121, 141, 131), (0.67, 0.55, 0.60))
    for y in (-1.26, 1.26):
        s.box((4.9, y, 1.33), (0.28, 0.20, 2.66), CASE, "Shutter guide jamb")
        s.box(
            (4.9, y, 1.10),
            (0.31, 0.29, 0.08),
            YELLOW,
            "Clearance witness at trolley height",
        )
    s.box((4.9, 0.0, 2.67), (0.58, 2.8, 0.28), STEEL, "Roll housing")
    for i in range(9):
        s.box(
            (4.9, 0, 1.53 + i * 0.111),
            (0.083, 2.46, 0.106),
            (126, 143, 139),
            "Roll-up steel blade",
        )
    s.box((4.9, 0, 1.485), (0.094, 2.45, 0.08), BLUE, "Actual shutter bottom beam")
    s.box((4.9, 0, 0.008), (0.072, 2.48, 0.011), YELLOW, "Threshold plane")
    for y in (-0.48, 0.48):
        s.box(
            (2.52, y, 0.022),
            (4.6, 0.07, 0.038),
            (107, 110, 96),
            "Straight trolley rails",
        )
    body_x = 2.54
    s.box(
        (body_x, 0, 0.40), (LENGTH / 1000, 0.76, 0.68), (79, 139, 150), "Trolley shell"
    )
    for x in (2.18, 2.90):
        for y in (-0.44, 0.44):
            s.cylinder((x, y, 0.11), 0.11, 0.078, CASE, "Trolley caster")
    for name, px in (("tail", body_x - 0.6), ("nose", body_x + 0.6)):
        s.mark(name, (px, 0, 0.755), BLUE, 0.063)
    for name, px in (("pitch0", body_x - 0.5), ("pitch1", body_x + 0.5)):
        s.mark(name, (px, 0.32, 0.75), YELLOW, 0.056)
    for line, p in (("0.60 m/s", (body_x, 0, 0.767)), ("1 m", (body_x, 0.30, 0.766))):
        s.label(line, p, 0.138)
    for suffix, dt in (("incoming", -1.0), ("outgoing", 0.95)):
        s.box(
            (4.92 + dt, -1.26, 0.022), (0.09, 0.36, 0.034), DAY, suffix + " sill brick"
        )
    cam = control_panel(s, 10.1, "CAM", {"opened": w["opened"], "closed": w["closed"]})
    arrival = control_panel(s, 17.1, "ARRIVAL", {k: w[k] for k in FIELDS[2:6]})
    for i in range(37):
        t0 = w["opened"] + (w["closed"] - w["opened"]) * i / 37
        t1 = w["opened"] + (w["closed"] - w["opened"]) * (i + 1) / 37
        s.beam(
            wheel(10.1, 0, 1.01, t0, 1.156),
            wheel(10.1, 0, 1.01, t1, 1.156),
            0.10,
            (173, 118, 56),
            "Raised fitted cam shoulder",
        )
    s.box((18.0, 2.3, 0.82), (1.55, 0.75, 1.62), (118, 128, 117), "Unused cabinet")
    s.box(
        (2.65, -4.20, 1.32),
        (0.25, 2.1, 2.63),
        (134, 141, 119),
        "Independent service gate",
    )
    s.box((1.6, -4.70, 0.10), (1.1, 0.95, 0.19), (111, 98, 76), "Idle spare pallet")
    s.shot((2.85, 0.0, 12), (2.85, 0.0, 0), 5.9, "tail", "nose", "pitch0", "pitch1")
    s.shot((10.1, 0, 12), (10.1, 0, 0), 3.85, *cam)
    s.shot((-0.4, -5.8, 2.82), (2.6, -4.15, 0.94), 4.35)
    s.shot((17.1, 0, 12), (17.1, 0, 0), 3.85, *arrival)
    return s


def layout() -> Record:
    return make_layout(FIELDS, WORLDS, dock, verdict)
