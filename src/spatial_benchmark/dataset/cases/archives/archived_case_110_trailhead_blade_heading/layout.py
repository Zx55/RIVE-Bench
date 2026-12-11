"""A trailhead hood obscures the actual blade from the overhead junction view."""

from math import cos, radians, sin

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "trailhead_blade_heading"
QUERY = "signed_blade_finite_trail_mouth"
TITLE = "Trailhead blade from the rear"
QUESTION = "From the brass marker, which trail entrance lies along the trail arrow's horizontal direction? Choose one."
OPTIONS = {k: f"Entrance {k}" for k in "ABCD"}
SOURCE = (1, 2)
RELEASE = (3, 1, 2)
LETTERS = tuple(OPTIONS)
FIELDS = tuple(f"{prefix}{k}" for k in OPTIONS for prefix in ("low", "high", "forward"))
BEARINGS = (20, 127, 213, 291)
XB = (-1550, 1550)
YB = (-1080, 1210)
COLORS = ((241, 111, 88), (76, 200, 211))
YELLOW = (248, 192, 64)
TIMBER = (153, 114, 79)
STONE = (151, 146, 117)
GREEN = (108, 136, 91)
GREY = (71, 95, 86)
MOUTH_HALF = 900
STATES = {"base": 27, "twin": 132}
SQUARING = 1000


def wind(deg: int, radius: int) -> tuple[int, int]:
    a = radians(deg)
    return round(radius * cos(a)), round(radius * sin(a))


def marks(phi: int) -> tuple[tuple[int, int], tuple[int, int]]:
    x, y = wind(phi, 3000)
    xx, yy = wind(phi + 90, MOUTH_HALF)
    return (x - xx, y - yy), (x + xx, y + yy)


def readings(
    dx: int, dy: int, left: tuple[int, int], right: tuple[int, int]
) -> tuple[int, ...]:
    return (
        left[0] * dy - left[1] * dx,
        dx * right[1] - dy * right[0],
        (left[0] + right[0]) * dx + (left[1] + right[1]) * dy,
    )


def world(angle: int) -> dict[str, int]:
    ray = wind(angle, 1100)
    values = [p for phi in BEARINGS for p in readings(*ray, *marks(phi))]
    return dict(zip(FIELDS, values, strict=True))


def verdict(w: dict[str, int]) -> str:
    return "".join(
        k
        for k in OPTIONS
        if all(w[f"{part}{k}"] > 0 for part in ("low", "high", "forward"))
    )


def pretty(s: Space):
    s.floor((0.25, 0.03), (12.2, 11.8), color=(154, 149, 116))
    for x, y, r in (
        (-4.81, 2.74, 0.24),
        (-3.77, 0.89, 0.28),
        (0.2, 4.67, 0.22),
        (4.20, 3.82, 0.26),
        (3.92, -3.38, 0.30),
        (-4.66, -3.55, 0.29),
        (-0.95, 4.82, 0.24),
        (4.73, 1.88, 0.31),
    ):
        s.cylinder((x, y, 1.02), r, 2.04, TIMBER, "Pine trunk")
        for j in range(3):
            s.cylinder(
                (x, y, 2.44 + j * 0.35),
                r * (5 - j),
                0.38,
                (88 + j * 7, 119 + j * 9, 77 + j * 6),
                "Trail trees",
            )
    for i in range(-4, 5):
        s.box(
            (i * 0.31, -5.0, 0.34), (0.068, 0.086, 0.68), TIMBER, "Access fence picket"
        )
    s.beam((-1.35, -5.0, 0.57), (1.35, -5.0, 0.57), 0.074, TIMBER, "Trail access fence")
    s.clutter((2.53, 3.12, 0.24), (123, 130, 110), (0.81, 0.66, 0.47))
    s.clutter((-2.41, -0.63, 0.17), (131, 111, 86), (0.71, 0.41, 0.32))


def trail(w: dict[str, int]) -> Space:
    angle = 27 if w["forwardA"] > 0 else 132
    s = Space(lighting=(0.56, 425))
    pretty(s)
    s.box((0, 0, 2.20), (2.82, 2.01, 0.12), (131, 142, 118), "Hood over the trail sign")
    for x, y in ((-0.8, -0.84), (0.8, -0.84), (-0.8, 0.84), (0.8, 0.84)):
        s.box((x, y, 1.10), (0.12, 0.13, 2.18), TIMBER, "Trail shelter post")
    s.cylinder((0, 0, 1.93), 0.095, 0.58, GREY, "Hanging brass center post")
    s.mark("origin", (0, 0, 1.56), YELLOW, 0.066)
    dx, dy = (v / 1000 for v in wind(angle, 1100))
    s.beam((0, 0, 1.63), (dx, dy, 1.63), 0.081, (91, 129, 112), "Ply direction blade")
    for shift in (-150, 150):
        x2 = dx * 0.76 - dy * shift / 1100
        y2 = dy * 0.76 + dx * shift / 1100
        s.beam(
            (x2, y2, 1.63), (dx, dy, 1.63), 0.081, (91, 129, 112), "Tapered arrow head"
        )
    s.mark("tip", (dx, dy, 1.56), YELLOW, 0.056)
    s.cylinder(
        (0, 0, 2.266), 0.1, 0.022, (175, 141, 73), "Brass marker on center post cap"
    )
    refs = {"f0": (XB[0], YB[0]), "fx": (XB[1], YB[0]), "fy": (XB[0], YB[1])}
    for k, (x, y) in refs.items():
        u, v = x / 1000, y / 1000
        color = COLORS[k != "f0"]
        s.cylinder((u, v, 0.625), 0.078, 1.23, STONE, "Bench orientation bollard")
        s.mark(k, (u, v, 1.264), color, 0.110)
    s.box((0.08, -1.17, 0.45), (2.91, 0.41, 0.11), TIMBER, "Asymmetric trail bench")
    s.box((-1.35, 1.13, 0.31), (0.33, 0.37, 0.60), STONE, "Clipped stone guide")
    inlets = []
    for k, phi, color in zip(OPTIONS, BEARINGS, PALETTE[:4], strict=True):
        p, q = marks(phi)
        x, y = wind(phi, 3000)
        x2, y2 = wind(phi, 4900)
        # Three parallel strips make a wide path leaving the two posts.
        for shift in (-540, 0, 540):
            a, b = wind(phi + 90, shift)
            s.beam(
                ((x + a) / 1000, (y + b) / 1000, 0.021),
                ((x2 + a) / 1000, (y2 + b) / 1000, 0.021),
                0.56,
                (163, 155, 127),
                "Leaving trail",
            )
        for suffix, (u, v) in zip(("lo", "hi"), (p, q), strict=True):
            u, v = u / 1000, v / 1000
            s.cylinder((u, v, 0.26), 0.071, 0.50, color, "Finite trail entrance post")
            name = k + suffix
            s.mark(name, (u, v, 0.513), color, 0.062)
            inlets.append(name)
        u, v = (d / 1000 for d in wind(phi, 2600))
        s.box(
            (u, v, 0.047),
            (0.285, 0.257, 0.052),
            (200, 189, 153),
            "Readable entrance letter",
        )
        s.label(k, (u, v, 0.079), 0.219)
    s.shot((0, 0, 18), (0, 0, 0), 10.75, *refs, *inlets, height_pixels=1010)
    s.shot((0, 0, 0.92), (0, 0, 3.2), 3.80, *refs, "origin", "tip", height_pixels=935)
    s.shot((2.0, -7.7, 1.82), (0.37, -5.17, 0.79), 3.50)
    return s


def layout() -> Record:
    return make_layout(FIELDS, {k: world(v) for k, v in STATES.items()}, trail, verdict)
