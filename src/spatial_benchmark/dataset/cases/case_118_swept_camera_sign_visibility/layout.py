"""Native camera rails, fitted riser, rectangular sign and movable occluding mask."""

from fractions import Fraction as F
from math import pi

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "swept_camera_sign_visibility"
S = 0.30
LETTERS = "ABCD"
BOX = ("X0", "X1", "Z0", "Z1")
FIELDS = (
    "depth",
    "sign_depth",
    "lift",
    *("active" + k for k in BOX),
    *("post" + k for k in BOX),
    *("sign" + k for k in BOX),
    *(c + k for c in LETTERS for k in ("0", "1", "z")),
)
BASE_WORLD = dict(
    zip(
        FIELDS,
        (
            6,
            12,
            4,
            -1,
            1,
            2,
            5,
            6,
            8,
            1,
            10,
            -1,
            1,
            3,
            9,
            -8,
            8,
            1,
            -10,
            -6,
            1,
            -7,
            3,
            5,
            12,
            16,
            1,
        ),
        strict=True,
    )
)
TWIN_WORLD = BASE_WORLD | {"lift": 0}
LEFT_MASK = BASE_WORLD | {"activeX0": -5, "activeX1": -3}
CONTROLS = {
    "low_riser": (TWIN_WORLD, "B"),
    "left_carriage": (LEFT_MASK, "C"),
    "deeper_mask": (BASE_WORLD | {"depth": 9}, "D"),
    "far_right_move_d": (BASE_WORLD | {"D0": 18, "D1": 22}, "BCD"),
    "taller_sign": (BASE_WORLD | {"signZ0": 0}, "B"),
    "center_only": (
        BASE_WORLD | {"signX0": 0, "signX1": 0, "signZ0": 6, "signZ1": 6},
        "ABC",
    ),
}


def sweep(w: dict[str, int], c: str, depth: F | int) -> tuple[F, F, F, F]:
    front = F(depth, w["sign_depth"])
    behind = 1 - front
    eye_z = w[c + "z"] + w["lift"]
    return (
        behind * w[c + "0"] + front * w["signX0"],
        behind * w[c + "1"] + front * w["signX1"],
        behind * eye_z + front * w["signZ0"],
        behind * eye_z + front * w["signZ1"],
    )


def avoids(swept: tuple[F, F, F, F], blocker: tuple[int, int, int, int]) -> bool:
    xl, xh, zl, zh = swept
    a, b, low, high = blocker
    return xh < a or b < xl or zh < low or high < zl


def answer(w: dict[str, int], *, endpoints_only: bool = False) -> str:
    masks = tuple(tuple(w[p + f] for f in BOX) for p in ("active", "post"))
    winners = []
    for c in LETTERS:
        worlds = (
            (w | {c + "1": w[c + "0"]}, w | {c + "0": w[c + "1"]})
            if endpoints_only
            else (w,)
        )
        if all(
            avoids(sweep(test, c, w["depth"]), mask)
            for test in worlds
            for mask in masks
        ):
            winners.append(c)
    return "".join(winners)


def ruler(
    s: Space,
    name: str,
    y: float,
    x0: int,
    x1: int,
    z0: int,
    z1: int,
    *,
    face: str,
) -> tuple[str, ...]:
    side = -1 if face == "front" else 1
    for x in range(x0, x1 + 1):
        s.box(
            (S * x, y, S * z0),
            (0.024, 0.037, 0.15 if x % 4 == 0 else 0.085),
            BASE,
            "Horizontal survey tick",
        )
        if x % 4 == 0 or x in (x0, x1):
            s.label(str(x), (S * x, y + side * 0.03, S * z0 - 0.14), 0.12, face=face)
    for z in range(z0, z1 + 1):
        s.box(
            (S * x0, y, S * z),
            (0.13 if z % 2 == 0 else 0.08, 0.04, 0.026),
            BASE,
            "Vertical survey tick",
        )
        if z % 2 == 0 or z in (z0, z1):
            s.label(str(z), (S * x0 - 0.15, y + side * 0.03, S * z), 0.13, face=face)
    data = (
        ("origin", x0, z0),
        ("axisX", x1, z0),
        ("axisZ", x0, z1),
    )
    for suffix, x, z in data:
        s.mark(
            name + suffix,
            (S * x, y + side * 0.055, S * z),
            PALETTE[4],
            0.072,
            face=face,
        )
    return tuple(name + k for k, _, _ in data)


def rail_views(s: Space, w: dict[str, int]) -> tuple[str, ...]:
    # A, B, and D are distinct moves on the same lower physical rail.
    for depth, members in ((1, "ABD"), (5, "C")):
        low = min(w[c + "0"] for c in members) - 1
        high = max(w[c + "1"] for c in members) + 1
        z = S * depth - 0.10
        s.beam((S * low, -0.21, z), (S * high, -0.21, z), 0.11, BASE, "Camera slide")
        for x in (low, high):
            s.box(
                (S * x, -0.20, max(0.06, z / 2)),
                (0.18, 0.25, max(0.10, z)),
                TIMBER,
                "Slide pedestal",
            )
    marks = ruler(s, "rail", 0.17, -12, 17, 3, 8, face="back")
    for i, c in enumerate(LETTERS):
        z = S * w[c + "z"]
        for end in "01":
            x = S * w[c + end]
            s.box((x, -0.07, z), (0.17, 0.14, 0.18), PALETTE[i], "Move limit marker")
            s.mark(c + end, (x, 0.038, z), PALETTE[i], 0.079, face="back")
            s.label(
                c + (" start" if end == "0" else " end"),
                (x, 0.045, z + 0.22),
                0.14,
                face="back",
            )
    s.label("CAMERA SLIDE LIMITS / BACK SURVEY", (0.78, 0.18, 2.45), 0.23, face="back")
    return (*marks, *(c + mode for c in LETTERS for mode in "01"))


def depth_views(s: Space, w: dict[str, int]) -> tuple[str, ...]:
    x = -4.62
    s.box((x, 1.80, 0.07), (0.40, 4.45, 0.15), TIMBER, "Side depth reference rail")
    for key, y, label in (
        ("trackDatum", 0, "SLIDE 0"),
        ("maskDatum", w["depth"], "MASK"),
        ("signDatum", w["sign_depth"], "SIGN 12"),
    ):
        s.box((x, S * y, 0.186), (0.72, 0.13, 0.11), BASE, "Depth datum bracket")
        s.mark(key, (x, S * y, 0.27), PALETTE[1], 0.083)
        s.label(label, (x - 0.49, S * y, 0.272), 0.17)
    for y in range(13):
        s.box(
            (x + 0.20, S * y, 0.185),
            (0.20 if y % 2 == 0 else 0.13, 0.02, 0.02),
            INK,
            "Depth tick",
        )
    return ("trackDatum", "maskDatum", "signDatum")


def solid_rectangle(
    s: Space,
    w: dict[str, int],
    p: str,
    y: float,
    hue: tuple[int, int, int],
    *,
    face: str,
) -> tuple[str, ...]:
    x0, x1, z0, z1 = (w[p + k] * S for k in BOX)
    s.box(
        ((x0 + x1) / 2, y, (z0 + z1) / 2),
        (x1 - x0, 0.12, z1 - z0),
        hue,
        p.capitalize() + " panel",
    )
    side = -1 if face == "front" else 1
    positions = (
        (x0, (z0 + z1) / 2),
        (x1, (z0 + z1) / 2),
        ((x0 + x1) / 2, z0),
        ((x0 + x1) / 2, z1),
    )
    for k, (x, z) in zip(BOX, positions, strict=True):
        s.mark(p + k, (x, y + side * 0.16, z), PALETTE[6], 0.067, face=face)
    return tuple(p + k for k in BOX)


def masks(s: Space, w: dict[str, int]) -> tuple[str, ...]:
    y = w["depth"] * S
    active = solid_rectangle(s, w, "active", y, PALETTE[0], face="back")
    post = solid_rectangle(s, w, "post", y, STONE, face="back")
    # The setting indicator is above all projected sightlines. The rectangular
    # occluders rest on pedestals below the paths of the accepted slides.
    s.box((0.40, y, 3.63), (6.30, 0.18, 0.14), TIMBER, "Punched overhead carrier")
    for x, symbol in ((0.0, "I"), (-1.2, "II")):
        s.box((x, y + 0.10, 3.63), (0.22, 0.13, 0.27), BASE, "Compatible mask detent")
        s.label(symbol, (x, y + 0.19, 3.90), 0.18, face="back")
    center = (w["activeX0"] + w["activeX1"]) * S / 2
    s.box(
        (center, y + 0.21, 3.63),
        (0.17, 0.14, 0.35),
        PALETTE[1],
        "Mounted carrier latch",
    )
    active_foot = S * w["activeZ0"]
    post_foot = S * w["postZ0"]
    post_center = S * (w["postX0"] + w["postX1"]) / 2
    s.box(
        (center, y, active_foot / 2),
        (0.19, 0.25, active_foot),
        BASE,
        "Active mask pedestal",
    )
    s.box((post_center, y, post_foot / 2), (0.21, 0.25, post_foot), BASE, "Post mount")
    s.label("FITTED MASK AND OUTER POST", (0.49, y + 0.19, 4.12), 0.21, face="back")
    cal = ruler(s, "mask", y + 0.11, -7, 9, 1, 11, face="back")
    return (*active, *post, *cal)


def riser(s: Space, w: dict[str, int]) -> tuple[str, ...]:
    x, y = 6.87, 0.07
    s.box((x, y + 0.13, 1.12), (1.54, 0.25, 2.15), TIMBER, "Camera height adapter")
    s.box((x, y - 0.04, 1.12), (0.28, 0.20, 1.88), BASE, "Riser slide")
    for depth, label in ((0, "FLUSH 0"), (4, "RAISED +4")):
        z = 0.57 + S * depth
        s.box((x, y - 0.17, z), (0.45, 0.12, 0.15), STONE, "Adapter stop")
        s.label(label, (x + 0.49, y - 0.215, z), 0.13, face="front")
    z = 0.57 + S * w["lift"]
    s.box((x, y - 0.26, z), (0.47, 0.15, 0.26), PALETTE[1], "Locked riser latch")
    s.mark("liftLatch", (x, y - 0.35, z), PALETTE[1], 0.074, face="front")
    for key, z in (("lift0", 0.57), ("lift4", 0.57 + 4 * S)):
        s.mark(key, (x - 0.46, y - 0.18, z), PALETTE[4], 0.075, face="front")
    s.label("FITTED CAMERA RISER", (x, y - 0.12, 2.36), 0.19, face="front")
    return ("lift0", "lift4", "liftLatch")


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((1.18, 1.8), (11.7, 6.5), color=(172, 169, 148))
    rail = rail_views(s, w)
    depth = depth_views(s, w)
    constraints = masks(s, w)
    lift = riser(s, w)
    ty = w["sign_depth"] * S
    sign = solid_rectangle(s, w, "sign", ty, PALETTE[3], face="front")
    s.label("SERVICE", (0, ty - 0.079, 1.75), 0.15, color=PALETTE[6], face="front")
    sign_marks = ruler(s, "sign", ty - 0.08, -3, 3, 1, 10, face="front")

    s.box(
        (7.10, 3.60, 0.86), (1.50, 0.41, 1.7), TIMBER, "Display case for spare fitting"
    )
    s.box((7.10, 3.39, 0.86), (1.20, 0.19, 0.59), BASE, "Detached spare mask")
    s.label("SPARE MASK", (7.10, 3.385, 1.48), 0.16, face="front")
    for x, y in ((-3.77, 2.57), (3.82, 2.82), (-3.75, 0.78), (5.56, 3.56)):
        s.clutter((x, y, 0.26), size=(0.38, 0.31, 0.44))

    s.shot(
        (-4.62, 1.8, 9.0),
        (-4.62, 1.8, 0.15),
        5.25,
        *depth,
        height_pixels=330,
        yaw=pi / 2,
    )
    s.shot((0.72, 0.85, 1.18), (0.72, -0.20, 1.18), 10.5, *rail, height_pixels=393)
    y = w["depth"] * S
    s.shot(
        (0.34, y + 0.82, 2.02),
        (0.34, y - 0.45, 2.02),
        6.08,
        *constraints,
        height_pixels=806,
    )
    s.shot(
        (0, ty - 0.72, 1.73),
        (0, ty + 0.02, 1.73),
        3.35,
        *sign,
        *sign_marks,
        height_pixels=1060,
    )
    s.shot((6.87, -2.1, 1.26), (6.87, 0.12, 1.26), 2.75, *lift, height_pixels=1020)
    s.shot((7.1, 2.03, 1.44), (7.1, 3.42, 0.92), 2.35, height_pixels=780)
    return s


def geometry() -> Record:
    worlds = {"base": BASE_WORLD, "twin": TWIN_WORLD}
    return make_layout(FIELDS, worlds, draw, answer)
