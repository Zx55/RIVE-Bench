"""Potting cart supported by interchangeable axles on a signed loading slope."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "potting_cart_pitched_support"
QUERY = "gravity_intercept_on_loading_lip"
TITLE = "Potting cart on a loading lip"
QUESTION = (
    "The solid uniform tub is fixed to the deck and is the only weight. The cart's "
    "wheels cannot slide on the fitted ramp or pull on it. Which base keeps the cart "
    "from tipping along the ramp? Choose one."
)
OPTIONS = {k: f"Base {k}" for k in "ABCD"}
SOURCE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
AXLES = ((-615, -380), (-330, -45), (20, 210), (245, 550))
COG = (50, 825)
GRADES = {"base": 325, "twin": -405}
FIELDS = tuple(
    ["projection"] + [f"{side}{k}" for k in OPTIONS for side in ("left", "right")]
)
MINT = (62, 209, 192)
GOLD = (247, 197, 66)
TEAL = (91, 133, 121)
MARK = (240, 103, 80)
PAVER = (172, 167, 146)
STEEL = (82, 97, 87)
WOOD = (154, 116, 79)


def state(grade: int) -> dict[str, int]:
    x, h = COG
    return dict(
        zip(
            FIELDS,
            (x * 1000 - h * grade, *(p * 1000 for ends in AXLES for p in ends)),
            strict=True,
        )
    )


def verdict(w: dict[str, int]) -> str:
    return "".join(
        k for k in OPTIONS if w["left" + k] < w["projection"] < w["right" + k]
    )


def mark2(
    s: Space, k: str, x: float, y: float, z: float, color: tuple[int, int, int] = MINT
) -> None:
    s.mark(k, (x, y, z), color, 0.045, face="front")


def support_gallery(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.53, 430))
    s.floor((6, 0), (23.5, 7.5), color=PAVER)
    s.box((5.3, 3.60, 1.36), (16.2, 0.16, 2.72), (140, 156, 129), "Potting shop wall")
    for x in (-0.8, 2.4, 5.6, 8.8, 12.0):
        s.box(
            (x, 3.49, 1.51), (1.96, 0.042, 1.38), (146, 177, 158), "Greenhouse window"
        )
    for x, y in ((1.4, 1.8), (4.7, 0.8), (10.0, 1.6), (13, 1.8), (-1.2, 2.65)):
        s.clutter((x, y, 0.26), WOOD, (0.70, 0.56, 0.52))
    x = 0
    deck0 = 0.42
    decktop = deck0 + 0.18
    s.box((x, 0, decktop - 0.042), (1.49, 0.80, 0.084), STEEL, "Light keyed deck")
    low, high = decktop, decktop + 1.29
    left_edge, right_edge = -0.25, 0.35
    s.box(
        ((left_edge + right_edge) / 2, 0, (low + high) / 2),
        (right_edge - left_edge, 0.49, high - low),
        TEAL,
        "Uniform solid tub",
    )
    s.box(
        (-0.75, -0.42, decktop - 0.015),
        (0.10, 0.03, 0.10),
        MARK,
        "Clipped forward deck rib",
    )
    for k, dx, z in (
        ("zeroX", 0, deck0),
        ("zeroZ", -0.66, deck0),
        ("zPitch", -0.66, deck0 + 1),
        ("xPitch", 0.70, deck0),
        ("xRef", -0.30, deck0),
        ("bodyL", left_edge, low),
        ("bodyR", right_edge, high),
    ):
        mark2(s, k, dx, -0.445, z, GOLD if k.startswith("body") else MINT)
    s.box(
        (-0.66, -0.44, deck0 + 0.48),
        (0.070, 0.032, 1.02),
        STEEL,
        "Signed profile gauge",
    )
    s.label("1 m", (-0.83, -0.469, deck0 + 0.49), 0.108, face="front")
    s.beam((-0.69, -0.411, 0.39), (0.69, -0.411, 0.39), 0.045, WOOD, "Axle datum strip")
    s.label("CHASSIS", (0.51, -0.44, 0.97), 0.116, face="front")
    s.shot(
        (0, -6.50, 1.04),
        (0, 0, 1.04),
        2.85,
        "zeroX",
        "zeroZ",
        "zPitch",
        "xPitch",
        "xRef",
        "bodyL",
        "bodyR",
        height_pixels=950,
    )
    # The ramp is a pair of full, rigid loading rails with the forward rib seated on them.
    origin = 3.60
    grade = (COG[0] * 1000 - w["projection"]) / (COG[1] * 1000)
    start = (origin - 1.22, 1.24 - grade * 1.22)
    end = (origin + 1.22, 1.24 + grade * 1.22)
    for y in (-0.38, 0.34):
        for vx in (start, end):
            s.box(
                (vx[0], y, vx[1] / 2), (0.20, 0.17, vx[1]), PAVER, "Raised ramp pillar"
            )
        s.beam(
            (start[0], y, start[1]),
            (end[0], y, end[1]),
            0.107,
            STEEL,
            "Fitted grade rail",
        )
    for k, (u, z) in (("rampL", start), ("rampR", end)):
        mark2(s, k, u, -0.491, z, GOLD)
    s.mark(
        "forward",
        (*((end[0] - 0.19, -0.45, end[1] - 0.06)),),
        MARK,
        0.051,
        face="front",
    )
    s.box((origin + 1.40, -0.29, 1.125), (0.052, 0.055, 2.25), STEEL, "Plumb frame")
    s.beam(
        (origin + 1.54, -0.395, 2.12),
        (origin + 1.54, -0.395, 1.43),
        0.016,
        MARK,
        "Free plumb line",
    )
    s.cylinder((origin + 1.54, -0.395, 1.37), 0.059, 0.111, WOOD, "Hanging plumb bob")
    s.shot((origin, -7, 1.19), (origin, 0, 1.19), 4.35, "rampL", "rampR")
    keys = []
    for i, (k, (left, right)) in enumerate(zip(OPTIONS, AXLES, strict=True)):
        x = 6.10 + i * 2.26
        color = PALETTE[i]
        for offset in (left / 1000, right / 1000):
            for y in (-0.34, 0.34):
                s.box((x + offset, y, 0.34), (0.115, 0.14, 0.52), color, "Wheel post")
                s.cylinder(
                    (x + offset, y, 0.129),
                    0.124,
                    0.16,
                    STEEL,
                    "Braked wheel silhouette",
                )
        for name, dx, row in (
            ("fl", -0.65, 0.43),
            ("fr", 0.35, 0.43),
            ("l", left / 1000, 0.115),
            ("r", right / 1000, 0.115),
        ):
            mark2(s, k + name, x + dx, -0.499, row)
            keys.append(k + name)
        s.box((x, 0, 0.425), (1.42, 0.70, 0.065), WOOD, "Keyed axle fixture chart")
        s.box(
            (x + 0.66, -0.355, 0.455), (0.105, 0.08, 0.10), MARK, "Forward fixture key"
        )
        s.label(k, (x, -0.448, 0.65), 0.185, face="front")
    s.shot((9.5, -10, 0.54), (9.5, 0, 0.54), 9.60, *keys, height_pixels=410)
    s.box(
        (15.41, 1.53, 0.62), (1.61, 0.76, 0.14), TEAL, "Spare folded potting platform"
    )
    for u in (14.84, 15.99):
        for v in (1.27, 1.78):
            s.box((u, v, 0.30), (0.117, 0.13, 0.56), STEEL, "Spare unmarked leg")
    s.box((15.55, 2.19, 0.39), (1.72, 0.39, 0.70), WOOD, "Aisle storage rack")
    s.clutter((15.46, 2.17, 0.90), (152, 129, 92), (0.61, 0.35, 0.32))
    s.clutter((16.61, 1.86, 0.18), (98, 123, 109), (0.55, 0.48, 0.36))
    s.box(
        (15.50, 3.36, 1.22), (3.51, 0.18, 2.38), (133, 150, 124), "Storage aisle wall"
    )
    s.shot((16.84, -0.63, 1.52), (15.54, 1.63, 0.61), 3.25)
    return s


def layout() -> Record:
    return make_layout(
        FIELDS, {k: state(v) for k, v in GRADES.items()}, support_gallery, verdict
    )
