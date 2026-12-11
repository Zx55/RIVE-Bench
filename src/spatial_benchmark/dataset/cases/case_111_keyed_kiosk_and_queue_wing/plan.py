"""Geometry of an indexed cylindrical sleeve and a separate queue screen."""

from itertools import product
from math import acos, atan2, ceil, cos, floor, hypot, pi, radians, sin, tau

from spatial_benchmark.verification.lean.bounded_options import BoundedReading

CASE_ID = "keyed_kiosk_and_queue_wing"
TITLE = "Keyed kiosk and queue wing"
QUERY = "whole_convex_stripe_visibility_with_fitted_screen"
QUESTION = (
    "From which floor studs can you see the whole white stripe on the kiosk? "
    "Keep your eye at stripe height and stand on the stud. Select all that apply."
)
OPTIONS = {c: "Stud " + c for c in "ABCD"}
SOURCE = (1, 2, 4, 5)
RELEASE = (1, 2, 3, 4, 5)
SCALE = 1000
RADIUS = 2.0
ARC = (-30, 30)
EYE_HEIGHT = 1.55
EYES = {"A": (8.0, 0.0), "B": (8.0, 4.0), "C": (0.0, 8.0), "D": (-8.0, 0.0)}
WING_X = (3.96, 4.04)
WING_BASE = (-0.34, 0.34)
OTHER_Y = 3.0
WING_ALTERNATE = (OTHER_Y - 0.34, OTHER_Y + 0.34)
BOUNDS_X = (-8.9, 8.9)
BOUNDS_Y = (-1.0, 8.9)
WING_FRAME = ((3.25, 4.75), (-0.71, 3.72))
SLEEVE_CENTER = (17.0, 0.45)
WING_CAP = 1.99

FIELDS = (
    "wingLo",
    "wingHi",
    *(letter + f for letter in OPTIONS for f in ("front", "short", "fanLo", "fanHi")),
    "endLoMaxA",
    "endHiMinA",
    "midLoA",
    "midHiA",
)
Interval = tuple[float, float]
Eye = tuple[Interval, Interval]
Point2 = tuple[float, float]


def envelope(values: list[float]) -> Interval:
    return min(values), max(values)


def critical(start: float, end: float, angles: tuple[float, ...]) -> list[float]:
    return [
        start,
        end,
        *(
            value
            for a in angles
            for k in range(-2, 3)
            if start <= (value := a + k * tau) <= end
        ),
    ]


def convex_minimum(eye: Eye, arc: Interval, radius: Interval) -> Interval:
    minima = []
    for x, y in product(*eye):
        angle = atan2(y, x)
        yaws = critical(*arc, (angle, angle + pi))
        minima.append(min(x * cos(a) + y * sin(a) for a in yaws))
    low = min(minima) - radius[1]
    # The minimum of linear supports is concave in the eye coordinates. Its
    # maximum can be bounded from above using any fixed interior witness.
    upper = min(
        max(x * cos(a) + y * sin(a) for x, y in product(*eye)) - radius[0]
        for a in (arc[0], sum(arc) / 2, arc[1])
    )
    return low, upper


def angle_box(eye: Eye, radius: Interval, ends: tuple[Interval, Interval]) -> Interval:
    outer = (ends[0][0], ends[1][1])
    inner = (ends[0][1], ends[1][0])
    if inner[1] < inner[0]:
        raise ValueError("The stripe endpoints do not enclose a guaranteed interior.")
    return convex_minimum(eye, outer, radius)[0], convex_minimum(eye, inner, radius)[1]


def spatial_box(radius: Interval, arc: Interval) -> tuple[Interval, Interval]:
    xs = [r * cos(a) for r in radius for a in critical(*arc, (0.0, pi))]
    ys = [r * sin(a) for r in radius for a in critical(*arc, (pi / 2, 3 * pi / 2))]
    return envelope(xs), envelope(ys)


def fan_at_face(eye: Eye, point: Eye, face: Interval) -> Interval:
    xs, ys = eye
    px, py = point
    if not px[1] < face[0] <= face[1] < xs[0]:
        raise ValueError(
            "Full section projection requires eye and stripe on opposite sides."
        )
    rays = [
        ey + (f - ex) * (y - ey) / (x - ex)
        for ex, ey, x, y, f in product(xs, ys, px, py, face)
    ]
    return envelope(rays)


def project(
    eye: Eye, radius: Interval, arc: Interval, faces: tuple[Interval, Interval]
) -> Interval:
    plane = (min(s[0] for s in faces), max(s[1] for s in faces))
    return fan_at_face(eye, spatial_box(radius, arc), plane)


def exact_sweep(eye: Point2, arc: Interval, faces: tuple[float, float]) -> Interval:
    ex, ey = eye
    distance = hypot(ex, ey)
    key = atan2(ey, ex)
    turn = acos(RADIUS / distance)
    angles = critical(*arc, (key - turn, key + turn))
    ys = [
        ey + (x - ex) * (RADIUS * sin(a) - ey) / (RADIUS * cos(a) - ex)
        for x, a in product(faces, angles)
    ]
    return envelope(ys)


def fields(turned: bool) -> dict[str, int]:
    angle = pi / 2 if turned else 0.0
    arc = tuple(radians(v) + angle for v in ARC)
    numbers = list(WING_BASE)
    for eye in EYES.values():
        ex, ey = eye
        angle_eye = atan2(ey, ex)
        support = min(
            ex * cos(a) + ey * sin(a) - RADIUS
            for a in critical(*arc, (angle_eye, angle_eye + pi))
        )
        stripe_x = spatial_box((RADIUS, RADIUS), arc)[0][1]
        short = WING_X[0] - max(ex, stripe_x)
        fan = (0.0, 0.0) if short > 0 else exact_sweep(eye, arc, WING_X)
        numbers.extend((support, short, *fan))
    low = exact_sweep(EYES["A"], (arc[0], arc[0]), WING_X)
    high = exact_sweep(EYES["A"], (arc[1], arc[1]), WING_X)
    mid = exact_sweep(EYES["A"], (angle, angle), WING_X)
    numbers.extend((low[1], high[0], *mid))
    return dict(zip(FIELDS, (round(SCALE * x) for x in numbers), strict=True))


def verdict(state: dict[str, int]) -> str:
    return "".join(
        key
        for key in OPTIONS
        if 0 < state[key + "front"]
        and (
            0 < state[key + "short"]
            or state[key + "fanHi"] < state["wingLo"]
            or state["wingHi"] < state[key + "fanLo"]
        )
    )


def units(pair: Interval) -> BoundedReading:
    # Add one fixed-point unit for rounding the exact physical witness.
    return floor(SCALE * pair[0]) - 1, ceil(SCALE * pair[1]) + 1
