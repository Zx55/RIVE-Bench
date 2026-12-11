"""Tangible slotted screen with an eccentric aperture and a reversible shaft."""

from fractions import Fraction as F
from math import ceil, floor, pi

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "reversible_slotted_screen"
TITLE = "Reversible slotted screen"
QUERY = "two_screen_opaque_union_with_finite_slot"
QUESTION = (
    "From which stations do the two opaque screens hide the entire marked strip? "
    "The fitted shaft tab shows which way round the slotted screen is mounted. "
    "Eye level matches the strip. Select all that apply."
)
OPTIONS = {k: f"Station {k}" for k in "ABCD"}
SOURCE = (2, 3, 4, 5, 6)
RELEASE = (1, 2, 3, 4, 5, 6)
LETTER_FIELDS = ("nlo", "nhi", "llo", "lhi", "rlo", "rhi")
FIELDS = ("stripLo", "stripHi") + tuple(
    field + k for k in OPTIONS for field in LETTER_FIELDS
)
EYES = (-5000, -2000, 6000, 8000)
PANEL_WIDTH = (-7200, -1000)
SHAFT_Y = -4.10
FITTED_SLOT = (-2300, -1900)
REVERSED_SLOT = (-6300, -5900)
NEAR_OPEN = (-3000, 1000)
FOCAL_STRIP = (-6000, 0)
SLAB = 30
EYE_LEVEL = 1.56
WALL_HEIGHT = 3.0
SLOT_HEIGHT = (1.19, 2.05)
PAINT = (68, 85, 84)
CASE = (127, 143, 131)
METRIC = (75, 195, 210)
BRASS = (243, 185, 58)
RED = (244, 108, 78)
FLOOR = (173, 164, 143)
NEAR_DATUM = ((3.15, 4.85), (-3.56, 1.56))
EYE_DATUM = ((-1.52, 1.52), (-6.1, 9.1))
LOOSE_DATUM = (-7.58, -0.62)
STRIP_DATUM = ((10.8, 13.2), (-6.67, 0.67))
SHAFT_DATUM = (7.02, 8.98)


def shadow(eye: int, slab: int, bounds: tuple[int, int]) -> tuple[int, int]:
    """Rounded outward enclosures of both projected edge extremal ordinates."""
    low, high = bounds
    values_lo = [F(eye) + F(12000, x) * (low - eye) for x in (slab - SLAB, slab + SLAB)]
    values_hi = [
        F(eye) + F(12000, x) * (high - eye) for x in (slab - SLAB, slab + SLAB)
    ]
    # Fixed-point micro-chart units leave over 10^5 units of decision margin.
    return (
        floor(min(values_lo) * 1000),
        ceil(max(values_hi) * 1000),
    )


def fields(reversed_leaf: bool) -> dict[str, int]:
    hole = REVERSED_SLOT if reversed_leaf else FITTED_SLOT
    values = [z * 1000 for z in FOCAL_STRIP]
    for eye in EYES:
        values.extend(
            z
            for p, ends in (
                (4000, NEAR_OPEN),
                (8000, (PANEL_WIDTH[0], hole[0])),
                (8000, (hole[1], PANEL_WIDTH[1])),
            )
            for z in shadow(eye, p, ends)
        )
    return dict(zip(FIELDS, values, strict=True))


def verdict(state: dict[str, int]) -> str:
    testlo, testhi = state["stripLo"], state["stripHi"]
    key = ""
    for c in OPTIONS:
        raw = iter(state[p + c] for p in LETTER_FIELDS)
        span = sorted(zip(raw, raw, strict=True))
        merged: list[tuple[int, int]] = []
        for lo, hi in span:
            if merged and lo < merged[-1][1]:
                before, upper = merged.pop()
                merged.append((before, max(hi, upper)))
            else:
                merged.append((lo, hi))
        if any(lo < testlo and testhi < hi for lo, hi in merged):
            key += c
    return key


def datum(
    s: Space, name: str, x0: float, x1: float, y0: float, y1: float, z: float = 0.027
) -> tuple[str, ...]:
    keys = (name + "O", name + "X", name + "Y")
    for k, point in zip(keys, ((x0, y0), (x1, y0), (x0, y1)), strict=True):
        s.mark(k, (*point, z), METRIC if k != keys[0] else RED, 0.078)
    size = 0.20 if name == "eye" else 0.15
    for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x0, y1))):
        offset_x = 0.23 if i != 1 else -0.23
        offset_y = -0.36 if i == 2 else 0.36
        label = (f"X{x0:g} Y{y0:g}", f"X{x1:g}", f"Y{y1:g}")[i]
        s.label(label, (x + offset_x, y + offset_y, z), size)
    return keys


def dark_panel(s: Space, x: float, opening: tuple[float, float] | None) -> None:
    parts = [(-3.0, 1.0, 0.0, WALL_HEIGHT)]
    if opening is not None:
        a, b = opening
        z0, z1 = SLOT_HEIGHT
        parts = [
            (PANEL_WIDTH[0] / 1000, a, 0.0, WALL_HEIGHT),
            (b, -1.0, 0.0, WALL_HEIGHT),
            (a, b, 0.0, z0),
            (a, b, z1, WALL_HEIGHT),
        ]
    for u, v, z0, z1 in parts:
        s.box(
            (x, (u + v) / 2, (z0 + z1) / 2),
            (0.060, v - u, z1 - z0),
            PAINT,
            "Continuous acoustic sheet",
        )
    # Small external base clips remain outside the test eye height.
    for y in (-2.8, 0.8) if opening is None else (-7.0, -1.2):
        s.box((x, y, 0.075), (0.37, 0.30, 0.15), CASE, "Floor clamp")


def slot_room(w: dict[str, int]) -> Space:
    rotation = w == fields(True)
    s = Space(lighting=(0.62, 420))
    s.floor((9.1, 0), (28.7, 22.0), color=FLOOR)
    for i in range(-4, 23, 2):
        s.box(
            (float(i), 0, 0.004),
            (0.009, 21.8, 0.002),
            (148, 137, 122),
            "Stage floor seam",
        )
    for j in range(-10, 12, 2):
        s.box(
            (9.1, float(j), 0.004),
            (28.5, 0.01, 0.002),
            (148, 137, 122),
            "Stage floor seam",
        )
    s.box((9.1, 10.45, 1.8), (28.75, 0.14, 3.6), (131, 145, 133), "Shop back wall")
    for x in (-2.2, 2.3, 5.6, 14.2, 19.0):
        s.box(
            (x, 10.31, 1.64), (1.9, 0.04, 1.36), (153, 184, 174), "High gallery window"
        )
    for x, y in (
        (-2.8, 9.3),
        (1.8, -8.1),
        (6.06, 2.94),
        (10.1, 4.44),
        (15.1, -3.76),
        (19.64, 4.03),
    ):
        s.clutter((x, y, 0.25), (141, 114, 84), (0.91, 0.61, 0.48))
    for x, y in ((13.95, 7.54), (16.8, 7.24), (20.9, -8.0)):
        s.box((x, y, 0.63), (1.66, 0.52, 0.12), (149, 116, 80), "Workshop bench")
        for dx in (-0.61, 0.61):
            s.box((x + dx, y, 0.29), (0.09, 0.42, 0.55), PAINT, "Workshop bench leg")
    station = datum(s, "eye", *EYE_DATUM[0], *EYE_DATUM[1])
    for key, y, color in zip(OPTIONS, EYES, PALETTE[:4], strict=True):
        yy = y / 1000
        s.cylinder((0, yy, 0.76), 0.086, 1.52, CASE, "Eye station pedestal")
        s.mark(key, (0, yy, EYE_LEVEL), color, 0.117)
        s.label(key, (0.24, yy + 0.32, 0.025), 0.34)
    dark_panel(s, 4.0, None)
    near_datum = datum(s, "near", *NEAR_DATUM[0], *NEAR_DATUM[1])
    for name, (x, y) in (("nearLo", (3.97, -3.0)), ("nearHi", (4.03, 1.0))):
        s.mark(name, (x, y, WALL_HEIGHT + 0.024), BRASS, 0.087)
    # The manufacturing survey uses the same loose leaf before the fixture is seated.
    original = tuple(u / 1000 for u in FITTED_SLOT)
    dark_panel(s, 20.0, original)
    s.box(
        (19.66, SHAFT_Y, 2.53),
        (0.49, 0.26, 0.22),
        CASE,
        "Loose fabrication spindle key",
    )
    loose_keys = []
    for key, y, z in (
        ("looseO", LOOSE_DATUM[0], 2.66),
        ("looseY", LOOSE_DATUM[1], 2.66),
        ("leftOuter", PANEL_WIDTH[0] / 1000, 1.56),
        ("slotLo", original[0], 1.56),
        ("slotHi", original[1], 1.56),
        ("rightOuter", -1.0, 1.56),
    ):
        s.mark(
            key,
            (19.90, y, z),
            METRIC if key.startswith("loose") else BRASS,
            0.074,
            face="front",
        )
        loose_keys.append(key)
    for y, lab in ((-7.58, "Y -7.58"), (-0.62, "Y -0.62")):
        s.box((19.97, y, 2.50), (0.058, 0.56, 0.22), CASE, "Shaft datum tag")
        s.label(lab, (19.85, y, 2.50), 0.11, face="front")
    s.mark(
        "slotUp",
        (19.90, sum(original) / 2, SLOT_HEIGHT[1]),
        METRIC,
        0.045,
        face="front",
    )
    s.mark(
        "slotDown",
        (19.90, sum(original) / 2, SLOT_HEIGHT[0]),
        METRIC,
        0.045,
        face="front",
    )
    loose_keys.extend(("slotUp", "slotDown"))
    s.label("FAR LEAF   + FIT", (19.85, SHAFT_Y, 2.80), 0.19, face="front")
    actual = tuple(u / 1000 for u in (REVERSED_SLOT if rotation else FITTED_SLOT))
    dark_panel(s, 8.0, actual)
    s.box((8.0, SHAFT_Y, 3.039), (0.32, 0.95, 0.105), CASE, "Reversible spindle body")
    s.cylinder((8.0, SHAFT_Y, 3.13), 0.117, 0.132, PAINT, "Vertical shaft")
    s.box((8.02, SHAFT_Y, 0.12), (0.45, 0.51, 0.24), CASE, "Lower shaft coupling")
    phase = -1 if rotation else 1
    s.box(
        (8.17, SHAFT_Y + phase * 0.31, 3.072),
        (0.24, 0.13, 0.106),
        PAINT,
        "Seated asymmetric shaft key",
    )
    s.mark("key", (8.22, SHAFT_Y + phase * 0.31, 3.132), RED, 0.068)
    for key, x, y in (
        ("shaftO", SHAFT_DATUM[0], -4.58),
        ("shaftX", SHAFT_DATUM[1], -4.58),
        ("shaftUp", 7.02, -3.65),
        ("shaftDown", 7.02, -4.54),
    ):
        s.mark(key, (x, y, 0.025), METRIC, 0.077)
    s.mark("shaftPivot", (8.0, SHAFT_Y, 3.211), BRASS, 0.045)
    s.mark("farFront", (7.97, -4.41, 3.13), BRASS, 0.049)
    s.mark("farBack", (8.03, -3.78, 3.13), BRASS, 0.049)
    s.label("FAR SHAFT", (8.62, -4.26, 0.025), 0.135)
    s.label("X7.02  Y-4.54", (7.34, -4.73, 0.025), 0.092)
    s.label("X8.98", (8.87, -4.73, 0.025), 0.10)
    s.label("Y-3.65", (7.22, -3.44, 0.025), 0.10)
    s.label("−", (7.53, -4.55, 0.025), 0.17)
    s.label("+", (7.53, -3.65, 0.025), 0.17)
    strip_datum = datum(s, "strip", *STRIP_DATUM[0], *STRIP_DATUM[1])
    s.box(
        (12, -3, EYE_LEVEL),
        (0.075, 6.0, 0.064),
        (76, 151, 105),
        "Complete marked rear strip",
    )
    s.box((12.19, -3, 0.742), (0.20, 6.18, 1.48), (155, 147, 125), "Rear wall cradle")
    for name, y in (("stripLower", -6.0), ("stripUpper", 0.0)):
        s.mark(name, (12.0, y, EYE_LEVEL + 0.041), BRASS, 0.092)
    s.box((16.35, 7.44, 1.06), (0.120, 2.30, 1.39), PAINT, "Unattached spare divider")
    for y in (6.71, 8.1):
        s.box(
            (16.34, y, 0.24), (0.34, 0.18, 0.36), CASE, "Spare divider trolley support"
        )
    s.shot((14.80, 5.10, 2.56), (16.28, 7.61, 0.88), 3.86)
    s.shot(
        (0, 1.50, 16),
        (0, 1.50, 0),
        16.25,
        *station,
        *OPTIONS,
        yaw=pi / 2,
        height_pixels=274,
    )
    s.shot(
        (4.0, -1.0, 14),
        (4.0, -1.0, 0),
        5.90,
        *near_datum,
        "nearLo",
        "nearHi",
        yaw=pi / 2,
        height_pixels=455,
    )
    s.shot(
        (17.5, SHAFT_Y, 1.93),
        (20.0, SHAFT_Y, 1.93),
        7.56,
        *loose_keys,
        height_pixels=580,
    )
    s.shot(
        (12.0, -3.0, 14),
        (12.0, -3.0, 0),
        8.25,
        *strip_datum,
        "stripLower",
        "stripUpper",
        yaw=pi / 2,
        height_pixels=445,
    )
    s.shot(
        (8.0, SHAFT_Y, 13),
        (8.0, SHAFT_Y, 0),
        2.51,
        "key",
        "shaftO",
        "shaftX",
        "shaftUp",
        "shaftDown",
        "shaftPivot",
        "farFront",
        "farBack",
        height_pixels=660,
    )
    return s


def layout() -> Record:
    return make_layout(
        FIELDS, {"base": fields(False), "twin": fields(True)}, slot_room, verdict
    )
