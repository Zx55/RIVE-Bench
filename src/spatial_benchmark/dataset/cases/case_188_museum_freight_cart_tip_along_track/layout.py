"""Two physical freight rails with equal endpoints and distinct interior grades."""

from itertools import pairwise
from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "museum_freight_cart_tip_along_track"
QUERY = "whole_route_secant_support"
TITLE = "Museum freight cart over a raised transfer line"
QUESTION = (
    "The cart moves slowly on the set track from the loading dock to the gallery. "
    "Its deck follows the pitch between wheel contacts, and its wheels cannot slide. "
    "Ignore the cart’s own weight. Each uniform block is fixed to the deck. Which arrangements can travel "
    "the entire route without tipping? Select all that apply."
)
OPTIONS = {k: f"Arrangement {k}" for k in "ABCD"}
SOURCE = (1, 2, 4, 5)
RELEASE = (1, 3, 2, 4, 5)
FIELDS = ("half", "upRun", "downRun") + tuple(
    f"{side}{k}" for k in OPTIONS for side in ("lo", "hi")
)
HALF = 750
LOADS = ((100, 1000), (-240, 1550), (670, 1000), (-125, 950))
ACTIVE = {"base": 0, "twin": 1}
RUNS = ((2000, 3900, 6600, 2000), (1600, 6000, 3300, 3600))
GRADES = ((0, 440, -260, 0), (0, 220, -400, 0))
WOOD = (139, 106, 78)
FLOOR = (176, 166, 151)
FRAME = (80, 100, 91)
MINT = (67, 214, 190)
ORANGE = (245, 149, 64)
SOLIDS = ((68, 137, 177), (176, 109, 75))
ROUTE_LIGHT = ((62, 196, 226), (245, 166, 86))


def state(index: int) -> dict[str, int]:
    lo, hi = min(GRADES[index]), max(GRADES[index])
    values = []
    for x, z in LOADS:
        values.extend((1000 * x - z * hi, 1000 * x - z * lo))
    return dict(
        zip(
            FIELDS,
            (HALF * 1000, RUNS[index][1] * 1000, RUNS[index][2] * 1000, *values),
            strict=True,
        )
    )


def verdict(w: dict[str, int]) -> str:
    return "".join(
        k for k in OPTIONS if -w["half"] < w[f"lo{k}"] <= w[f"hi{k}"] < w["half"]
    )


def line(grade: tuple[int, ...], runs: tuple[int, ...]) -> list[tuple[float, float]]:
    x, z = 0, 0.42
    segments = [(x, z)]
    for pitch, width in zip(grade, runs, strict=True):
        x += width / 1000
        z += pitch * width / 1_000_000
        segments.append((x, z))
    if abs(z - 0.42) > 1e-8:
        raise ValueError(
            "The leading and trailing rail stations must share the same level."
        )
    return segments


def scene(w: dict[str, int]) -> Space:
    active = 0 if w["upRun"] == RUNS[0][1] * 1000 else 1
    s = Space(lighting=(0.53, 465))
    s.floor((13, 0), (36.6, 9.45), color=FLOOR)
    s.box((12.5, 4.20, 1.85), (35.0, 0.16, 3.7), (139, 147, 138), "Freight side wall")
    for index in range(-4, 31):
        s.box(
            (float(index), 0, 0.004),
            (0.016, 9.28, 0.003),
            (148, 141, 126),
            "Gallery paving joint",
        )
    for index in range(-4, 5):
        s.box(
            (13, float(index), 0.004),
            (36.0, 0.016, 0.003),
            (148, 141, 126),
            "Gallery paving joint",
        )
    for x in (-3.3, 0.6, 8.05, 13.6, 17.5, 20.2, 25.7, 29.8):
        s.clutter((x, 3.18, 0.45), WOOD, (1.34, 0.61, 0.90))
        s.clutter((x + 0.3, 2.62, 0.21), (127, 141, 109), (0.52, 0.67, 0.42))
    markers = []
    for i, (y, color) in enumerate(zip((-1.61, 1.61), SOLIDS, strict=True)):
        curve = line(GRADES[i], RUNS[i])
        for yy in (y - 0.38, y + 0.38):
            for before, after in pairwise(curve):
                px, pz = before
                ax, az = after
                s.beam(
                    (px, yy, pz),
                    (ax, yy, az),
                    0.103,
                    color,
                    "Physical grade running rail",
                )
            for x, z in curve:
                s.box((x, yy, z / 2), (0.154, 0.132, z), FRAME, "Height pier")
        for p, (x, z) in enumerate(curve[1:4]):
            s.box(
                (x, y - 0.442, z + 0.084),
                (0.143, 0.041, 0.23),
                color,
                "Index at grade break",
            )
            key = f"route{i}-{p}"
            s.mark(key, (x, y - 0.482, z + 0.10), ROUTE_LIGHT[i], 0.071, face="front")
            markers.append(key)
        for offset in (-0.36, 0.36):
            s.beam(
                (-3.4, offset, 0.42),
                (-2.9, offset, 0.42),
                0.10,
                FRAME,
                "Common entry rail",
            )
            s.beam(
                (-2.9, offset, 0.42),
                (0, y + offset, 0.42),
                0.094,
                color,
                "Fixed switch branch",
            )
    y = (-0.26, 0.26)[active]
    s.beam(
        (-2.7, -0.04, 0.455),
        (-2.04, y, 0.455),
        0.128,
        ORANGE,
        "Fitted movable guide tongue",
    )
    sw = (("blue", -0.26), ("amber", 0.26))
    for i, (name, offset) in enumerate(sw):
        s.mark("socket" + name, (-1.89, offset, 0.512), ROUTE_LIGHT[i], 0.062)
    s.mark("switch", (-2.04, y, 0.536), ORANGE, 0.065)
    s.box((-2.31, 0, 0.068), (1.20, 1.22, 0.13), FRAME, "Fixed steel switch housing")
    s.shot((-2.18, 0, 11), (-2.18, 0, 0), 3.38, "socketblue", "socketamber", "switch")
    s.mark("trackZero", (-0.25, -2.08, 0.43), MINT, 0.08, face="front")
    s.mark("trackX", (0.75, -2.08, 0.43), MINT, 0.08, face="front")
    s.beam(
        (-0.25, -2.057, 0.43),
        (0.75, -2.057, 0.43),
        0.048,
        FRAME,
        "Known metre calibration bar",
    )
    s.label("1 m", (0.25, -2.14, 0.29), 0.13, face="front")
    s.shot(
        (7.22, -22.0, 1.4),
        (7.22, 0, 1.4),
        16.30,
        *markers,
        "trackZero",
        "trackX",
        height_pixels=440,
    )
    s.shot((18.0, 4.13, 2.03), (16.3, 2.54, 0.65), 3.55)
    cx = 17.41
    ch = 1.08
    s.box((cx, 0, ch + 0.19), (2.23, 0.70, 0.10), WOOD, "Light rail deck side")
    for dx in (-0.75, 0.75):
        s.cylinder((cx + dx, 0, ch - 0.15), 0.15, 0.16, FRAME, "Equal rail wheel")
    for k, dx, dz in (
        ("axle0", -0.75, -0.15),
        ("axle1", 0.75, -0.15),
        ("body0", -0.5, 0.29),
        ("body1", 0.5, 0.29),
    ):
        s.mark(k, (cx + dx, -0.390, ch + dz), MINT, 0.063, face="front")
    s.label("1 m", (cx, -0.45, ch + 0.38), 0.14, face="front")
    s.shot((cx, -10, 1.09), (cx, 0, 1.09), 3.58, "axle0", "axle1", "body0", "body1")
    load_keys = []
    for i, (k, (dx, dz)) in enumerate(zip(OPTIONS, LOADS, strict=True)):
        cx = 21.03 + i * 2.57
        ex, ez = dx / 1000, dz / 1000
        base = 0.41
        bottom = 0.28
        upper = 2 * ez - bottom
        left, right = ex - 0.41, ex + 0.41
        s.box((cx, 0, base + 0.240), (2.19, 0.73, 0.08), WOOD, "Block placement deck")
        s.box(
            (cx + ex, 0, base + ez),
            (0.82, 0.52, upper - bottom),
            PALETTE[i],
            "Uniform freight block",
        )
        for field, offset, zz in (
            ("base", 0, 0),
            ("x0", -0.50, 0.225),
            ("x1", 0.5, 0.225),
            ("z0", -0.88, 0),
            ("z1", -0.88, 1.0),
            ("left", left, bottom),
            ("right", right, upper),
        ):
            key = k + field
            s.mark(
                key,
                (cx + offset, -0.421, base + zz),
                ORANGE if field in ("left", "right") else MINT,
                0.044,
                face="front",
            )
            load_keys.append(key)
        s.label(k, (cx, -0.48, 0.233), 0.17, face="front")
        s.beam(
            (cx - 0.88, -0.391, base),
            (cx - 0.88, -0.391, base + 1.0),
            0.036,
            FRAME,
            "Known metre side datum",
        )
    s.shot((24.84, -15, 1.92), (24.84, 0, 1.92), 10.55, *load_keys, height_pixels=600)
    return s


def layout() -> Record:
    return make_layout(FIELDS, {k: state(i) for k, i in ACTIVE.items()}, scene, verdict)
