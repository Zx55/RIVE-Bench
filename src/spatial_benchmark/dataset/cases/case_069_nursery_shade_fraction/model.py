"""Nursery structures with physical chart pins and deployment capture stages."""

from math import cos, sin, tau

import numpy as np

from .geometry import World
from .mesh import RGB, Scene

MINT = (102, 146, 136)
STONE = (161, 155, 126)
WARM = (172, 124, 77)
BROWN = (104, 83, 56)
BOARD_HIGH = (130, 97, 64)
BOARD_LOW = (99, 134, 119)
DARK = (56, 76, 66)
CREAM = (234, 226, 186)
METAL = (131, 148, 142)
ORANGE = (194, 113, 58)
GREEN = (69, 134, 97)
SKY = (169, 188, 177)
PALE = (209, 199, 155)
DIRT = (127, 102, 76)
SHADOW = (90, 95, 73)

POSES = {
    "01": {"eye": [10.42, -5.34, 3.38], "aim": [9.92, 0.13, 0.79], "focal_width": 0.87},
    "02": {"eye": [3.80, -7.60, 4.65], "aim": [-2.60, 0.61, 1.58], "focal_width": 0.91},
    "03": {"eye": [3.12, -5.39, 4.62], "aim": [-0.37, 0.78, 0.61], "focal_width": 0.88},
    "04": {
        "eye": [-1.53, -4.78, 1.63],
        "aim": [-1.44, -1.31, 1.28],
        "focal_width": 0.96,
    },
    "05": {"eye": [0.00, -0.16, 13.0], "aim": [0.00, -0.04, 0.0], "focal_width": 0.74},
}


def tone(c: RGB, delta: int) -> RGB:
    return tuple(max(0, min(255, v + delta)) for v in c)


def plate(
    s: Scene,
    tags: list,
    x: float,
    y: float,
    z: float,
    width: float,
    height: float,
    title: str,
    c: RGB = DARK,
    floor: bool = False,
) -> None:
    if floor:
        s.box((x, y, z), (width, height, 0.022), c)
        tags.append(
            (
                (x, y, z + 0.014),
                (1, 0, 0),
                (0, 1, 0),
                width - 0.03,
                height - 0.028,
                title,
            )
        )
    else:
        s.box((x, y, z), (width, 0.033, height), c)
        tags.append(
            (
                (x, y - 0.020, z),
                (1, 0, 0),
                (0, 0, 1),
                width - 0.036,
                height - 0.033,
                title,
            )
        )


def nursery(s: Scene, tags: list) -> None:
    for x in np.arange(-8, 15, 0.5):
        for y in np.arange(-7, 8, 0.5):
            n = round(6 * cos(6 * x + 16 * y) + 3 * sin(8 * x - 11 * y))
            s.box((x + 0.248, y + 0.248, -0.033), (0.491, 0.492, 0.06), tone(STONE, n))
    for x in np.arange(-8, 15.5, 0.75):
        s.box((x, 4.74, 0.88), (0.108, 0.123, 1.76), tone(METAL, int(cos(x * 17) * 9)))
        s.box((x, 4.74, 1.78), (0.16, 0.18, 0.078), DARK)
    for z in (0.23, 0.73, 1.48):
        s.box((3.56, 4.742, z), (23.43, 0.075, 0.053), DARK)
    rng = np.random.default_rng(71021)
    for i in range(105):
        x = float(rng.uniform(-8, 15))
        y = float(rng.uniform(4.95, 8.1))
        h = float(rng.uniform(0.15, 0.84))
        for angle in np.linspace(0, tau, 7, endpoint=False):
            twig = (x + cos(angle) * h * 0.22, y + sin(angle) * h * 0.22, h)
            s.put_face(
                [
                    (x, y, 0),
                    twig,
                    (
                        twig[0] - 0.053 * sin(angle),
                        twig[1] + 0.07 * cos(angle),
                        h * 0.64,
                    ),
                ],
                tone(GREEN, (i * 7) % 27 - 14),
            )
    for i, (x, y) in enumerate(
        ((-6.53, 3.7), (-5.15, 3.8), (4.58, 3.9), (5.38, 3.75), (12.4, 3.0))
    ):
        s.cylinder((x, y, 0.012), (x, y, 0.36), 0.21, WARM, 24)
        s.cylinder((x, y, 0.36), (x, y, 0.407), 0.26, WARM, 24)
        s.cylinder((x, y, 0.403), (x, y, 0.428), 0.215, DIRT, 20)
        for a in np.linspace(0, tau, 8, endpoint=False):
            p = (x + 0.37 * cos(a), y + 0.32 * sin(a), 0.91 + 0.06 * cos(2 * a))
            s.put_face(
                [
                    (x, y, 0.42),
                    p,
                    (p[0] - 0.043 * sin(a), p[1] + 0.061 * cos(a), p[2] - 0.11),
                ],
                tone(GREEN, 8 if i % 2 else -5),
            )
    s.box((7.1, 4.68, 0.77), (2.04, 0.61, 0.081), BROWN)
    for x in (6.25, 7.96):
        s.box((x, 4.7, 0.38), (0.13, 0.51, 0.78), METAL)


def ground_chart(
    s: Scene, tags: list, x_start: int, x_end: int, y0: float, y_first: int, y_last: int
) -> None:
    s.box(((x_start + x_end) / 2, y0, 0.012), (x_end - x_start, 0.046, 0.026), MINT)
    for x in range(x_start, x_end + 1):
        s.box((x, y0, 0.032), (0.018, 0.088, 0.013), CREAM)
        plate(s, tags, x, y0 - 0.142, 0.018, 0.38, 0.15, f"X {x}", DARK, True)
    x = x_start + 0.11
    s.box((x, (y_first + y_last) / 2, 0.013), (0.041, y_last - y_first, 0.025), ORANGE)
    for y in range(y_first, y_last + 1):
        s.box((x, y, 0.032), (0.086, 0.019, 0.010), CREAM)
        plate(s, tags, x - 0.195, y, 0.019, 0.35, 0.145, f"Y {y}", DARK, True)


def post_and_shadow(s: Scene, tags: list, w: World) -> None:
    x, y, z = 9.18, 0.17, w["post_height"]
    s.cylinder((x, y, 0.012), (x, y, z - 0.052), 0.039, DARK, 25)
    for h in np.arange(0.20, z, 0.20):
        s.cylinder(
            (x, y, h - 0.007),
            (x, y, h + 0.009),
            0.048,
            MINT if round(h * 5) % 5 else PALE,
            14,
        )
    s.cylinder((x, y, z - 0.065), (x, y, z), 0.059, CREAM, 26)
    s.cylinder((x, y, -0.001), (x, y, 0.015), 0.098, ORANGE, 25)
    plate(s, tags, 8.69, y - 0.11, 0.020, 0.86, 0.202, "POST Z 2.20", DARK, True)
    ground_chart(s, tags, 8, 12, -1.26, -1, 2)


def board(s: Scene, rect: list, height: float, kind: str) -> None:
    x0, y0, x1, y1 = rect
    c = BOARD_HIGH if kind == "U" else BOARD_LOW
    # Four plumb brackets keep the board and the horizontal chart registered.
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, height), (x1 - x0, y1 - y0, 0.077), c)
    for y in (y0 + 0.074, y1 - 0.074):
        s.box(
            ((x0 + x1) / 2, y, height + 0.041),
            (x1 - x0 - 0.08, 0.085, 0.025),
            tone(c, -26),
        )
    for x in np.linspace(x0 + 0.19, x1 - 0.19, 16):
        s.box(
            (x, (y0 + y1) / 2, height + 0.041),
            (0.031, y1 - y0 - 0.16, 0.021),
            tone(c, 12),
        )
    for m, x in enumerate((x0, x1)):
        for n, y in enumerate((y0, y1)):
            s.cylinder((x, y, 0.045), (x, y, height - 0.034), 0.047, METAL, 12)
            s.cylinder((x, y, 0), (x, y, 0.038), 0.104, WARM, 20)
            s.cylinder(
                (x, y, height + 0.032), (x, y, height + 0.065), 0.059, ORANGE, 22
            )
            s.cylinder((x, y, height + 0.066), (x, y, height + 0.071), 0.025, CREAM, 20)
            for h in np.arange(0.30, height, 0.30):
                s.cylinder(
                    (x, y, h - 0.013),
                    (x, y, h + 0.013),
                    0.056,
                    MINT if int(round(h * 10)) % 9 else ORANGE,
                    12,
                )


def seat_frame(s: Scene, tags: list, w: World, occupied: bool) -> None:
    z = w["elevations"][1]
    for t, shift in enumerate(w["lower_seats"], 1):
        x = w["lower_template"][0] + shift[0]
        col = GREEN if t == 1 else ORANGE
        for zz in (z - 0.085, z + 0.071):
            s.box((x, -1.29, zz), (0.213, 0.26, 0.043), col)
        s.box((x, -1.20, z - 0.003), (0.225, 0.052, 0.183), DARK)
        plate(s, tags, x, -1.438, z + 0.219, 0.52, 0.139, f"STOP {t}", col)
        if occupied and t == 1 + w["occupied_seat"]:
            s.box((x, -1.401, z - 0.010), (0.126, 0.335, 0.095), METAL, -0.012)
            s.cylinder((x, -1.573, z - 0.010), (x, -1.605, z - 0.010), 0.059, CREAM, 24)
    for qx in (-2.13, -0.55):
        s.box((qx, -1.43, z - 0.115), (0.051, 0.048, 0.026), CREAM)
    s.box((-1.42, -1.16, z - 0.005), (2.97, 0.084, 0.28), DARK)
    if not occupied:
        for t in w["lower_seats"]:
            x = w["lower_template"][0] + t[0]
            s.box((x, -1.53, z + 0.05), (0.09, 0.19, 0.027), DARK)
            s.cylinder(
                (x, -1.59, z + 0.06), (x, -1.59, z + 0.071), 0.049, VIVID_GREEN, 22
            )
            s.cylinder((x, -1.59, z + 0.071), (x, -1.59, z + 0.075), 0.020, CREAM, 16)
    for x in (-2.92, 0.09):
        s.box((x, -1.16, z - 0.56), (0.11, 0.115, 1.34), METAL)
        s.box((x, -1.17, 0.034), (0.245, 0.204, 0.051), DARK)
    if occupied:
        # An opaque fascia leaves a direct view of both seat mouths only.
        s.box((-1.42, -1.33, z + 0.447), (3.44, 0.12, 0.30), BOARD_LOW)
        s.box((-1.42, -1.34, z - 0.431), (3.44, 0.11, 0.24), BOARD_LOW)
        plate(
            s, tags, -1.43, -1.401, z + 0.48, 1.69, 0.151, "LOWER BOARD / FITTED", DARK
        )
    else:
        plate(
            s, tags, -1.42, -1.444, z - 0.304, 1.73, 0.151, "LOWER BOARD / CHECK", DARK
        )


def beds(s: Scene, tags: list, w: World) -> None:
    pal = {"A": WARM, "B": MINT, "C": GREEN, "D": ORANGE}
    rng = np.random.default_rng(872)
    for k, (x0, y0, x1, y1) in w["trays"].items():
        s.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.012), (x1 - x0, y1 - y0, 0.042), DIRT)
        for x, y, a, b in (
            ((x0 + x1) / 2, y0, x1 - x0, 0.051),
            ((x0 + x1) / 2, y1, x1 - x0, 0.051),
            (x0, (y0 + y1) / 2, 0.051, y1 - y0),
            (x1, (y0 + y1) / 2, 0.051, y1 - y0),
        ):
            s.box((x, y, 0.047), (a, b, 0.038), pal[k])
        for i in range(38):
            x = float(rng.uniform(x0 + 0.08, x1 - 0.08))
            y = float(rng.uniform(y0 + 0.08, y1 - 0.08))
            rr = float(rng.uniform(0.039, 0.069))
            s.cylinder((x, y, 0.035), (x, y, 0.050), rr, tone(DIRT, 21), 9)
            s.put_face(
                [
                    (x - rr, y, 0.055),
                    (x, y + rr * 0.70, 0.075),
                    (x + rr, y, 0.055),
                    (x, y - rr * 0.58, 0.064),
                ],
                tone(GREEN, 12 if i % 2 else -7),
            )
        for x in (x0, x1):
            for y in (y0, y1):
                bed_pin(s, x, y, k)
        plate(
            s, tags, (x0 + x1) / 2, y0 - 0.10, 0.044, 0.47, 0.205, k, (28, 48, 43), True
        )
    ground_chart(s, tags, -4, 4, -3.018, -2, 4)


CHART_BLUE = (39, 110, 178)
CHART_YELLOW = (232, 183, 63)
VIVID_GREEN = (55, 147, 93)
VIVID_RUST = (185, 83, 44)
REFERENCE = {
    1: ((8.10, -1.15), (11.40, -1.15), (8.32, 1.41), (11.40, 1.41)),
    2: ((-5.70, -1.42), (1.00, -1.42), (-5.70, 2.80), (1.00, 2.80)),
    3: ((-2.28, -1.59), (1.03, -1.59), (-2.58, 3.56), (1.03, 3.56)),
    5: ((-4.20, -2.77), (4.20, -2.77), (-4.20, 2.71), (4.20, 2.71)),
}


def chart_level(w: World, role: int) -> float:
    return (
        w["elevations"][role - 2] + 0.071
        if role in (2, 3)
        else (0.086 if role == 5 else 0.020)
    )


def pins(s: Scene, tags: list, w: World, role: int) -> None:
    h = chart_level(w, role)
    for i, (x, y) in enumerate(REFERENCE[role]):
        c = CHART_YELLOW if i in (0, 3) else CHART_BLUE
        if h > 0.1:
            s.cylinder((x, y, 0.013), (x, y, h - 0.036), 0.019, METAL, 14)
            s.cylinder((x, y, 0.005), (x, y, 0.018), 0.059, c, 20)
        s.cylinder((x, y, h - 0.028), (x, y, h - 0.004), 0.052, c, 24)
        s.cylinder((x, y, h - 0.003), (x, y, h), 0.023, CREAM, 20)
        move_x = 0.40 if i in (0, 2) else -0.40
        move_y = 0.17 if i in (0, 1) else -0.17
        if role in (2, 3):
            s.box(
                (x + move_x / 2, y + move_y / 2, h - 0.074),
                (abs(move_x), 0.028, 0.028),
                METAL,
            )
        plate(
            s,
            tags,
            x + move_x,
            y + move_y,
            h - (0.051 if role in (2, 3) else 0.012),
            0.67,
            0.142,
            f"{x:g} / {y:g}",
            DARK,
            True,
        )


def bed_pin(s: Scene, x: float, y: float, label: str) -> None:
    color = VIVID_GREEN if label in "AC" else VIVID_RUST
    s.cylinder((x, y, 0.057), (x, y, 0.081), 0.066, color, 23)
    s.cylinder((x, y, 0.082), (x, y, 0.086), 0.024, CREAM, 18)


def shade_locators(w: World, role: int) -> dict:
    data = {}
    if role in REFERENCE:
        q = chart_level(w, role)
        data.update(
            {f"chart{i}": (x, y, q) for i, (x, y) in enumerate(REFERENCE[role])}
        )
    if role == 1:
        x, y, h = 9.18, 0.17, w["post_height"]
        sx, sy = w["sun_run_per_height"]
        data.update(foot=(x, y, 0.015), shadow=(x + h * sx, y + h * sy, 0.0))
    if role in (2, 3):
        bounds = w["upper_board" if role == 2 else "lower_template"]
        z = w["elevations"][role - 2] + 0.071
        for i, (x, y) in enumerate(
            (
                (bounds[0], bounds[1]),
                (bounds[2], bounds[1]),
                (bounds[0], bounds[3]),
                (bounds[2], bounds[3]),
            )
        ):
            data[f"corner{i}"] = (x, y, z)
        if role == 3:
            for i, t in enumerate(w["lower_seats"]):
                data[f"stop{i}"] = (w["lower_template"][0] + t[0], -1.59, z)
    if role == 4:
        z = w["elevations"][1] - 0.010
        for i, t in enumerate(w["lower_seats"]):
            data[f"stop{i}"] = (w["lower_template"][0] + t[0], -1.605, z)
    if role == 5:
        for k, b in w["trays"].items():
            for i, (x, y) in enumerate(
                ((b[0], b[1]), (b[2], b[1]), (b[0], b[3]), (b[2], b[3]))
            ):
                data[f"{k}{i}"] = (x, y, 0.086)
    return data


def world(w: World, role: str) -> tuple[Scene, list]:
    s = Scene()
    tags = []
    nursery(s, tags)
    if int(role) in REFERENCE:
        pins(s, tags, w, int(role))
    if role == "01":
        post_and_shadow(s, tags, w)
    if role == "02":
        upper = w["upper_board"]
        h = w["elevations"][0]
        board(s, upper, h, "U")
        plate(
            s,
            tags,
            (upper[0] + upper[2]) / 2,
            upper[1] - 0.04,
            h - 0.17,
            1.85,
            0.163,
            "UPPER BOARD  Z 2.64",
        )
        ground_chart(s, tags, -6, 2, -1.64, -1, 3)
    if role == "03":
        rect = w["lower_template"]
        h = w["elevations"][1]
        board(s, rect, h, "L")
        plate(s, tags, -2.0, 0.47, h + 0.076, 0.098, 0.094, " ", DARK, True)
        plate(s, tags, -0.59, -1.376, h + 0.067, 1.20, 0.164, "LOWER Z 1.19")
        seat_frame(s, tags, w, False)
        ground_chart(s, tags, -3, 3, -2.02, -1, 4)
    if role == "04":
        seat_frame(s, tags, w, True)
    if role == "05":
        beds(s, tags, w)
    return s, tags
