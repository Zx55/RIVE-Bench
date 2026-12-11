"""Common coastal geometry and the four answer-bearing variation groups."""

from itertools import pairwise
from math import cos, sin, tau

import numpy as np

from .geometry import Point, World
from .mesh import RGB, Scene

SKY = (174, 198, 196)
TIDE = (116, 159, 161)
GRASS = (129, 133, 91)
SAND = (183, 172, 138)
COMPOSITE = (143, 135, 116)
WOOD = (145, 118, 84)
SIDING = (145, 119, 87)
DECK = (169, 150, 112)
EDGE = (108, 91, 68)
INK = (43, 66, 64)
TRAIL = (243, 229, 177)
RED = (177, 80, 50)
ZINC = (170, 179, 173)
TEAL = (65, 137, 133)
BRASS = (212, 151, 68)
PIN_PAINT = (70, 210, 29)


def variation(color: RGB, amount: int) -> RGB:
    return tuple(max(0, min(255, v + amount)) for v in color)


def plank_deck(scene: Scene, height: float, center: Point, size: Point) -> None:
    cx, cy = center
    length, width = size
    scene.box((cx, cy, height - 0.085), (length, width, 0.14), EDGE)
    ys = np.linspace(cy - width / 2, cy + width / 2, 23)
    for i, (y0, y1) in enumerate(pairwise(ys)):
        scene.box(
            (cx, float((y0 + y1) / 2), height - 0.013),
            (length, float(y1 - y0 - 0.014), 0.026),
            variation(DECK, (i * 17) % 19 - 10),
        )
        for j in range(1, 5):
            x = cx - length / 2 + j * length / 5 + (0.53 if i % 2 else 0)
            scene.box(
                (x, float((y0 + y1) / 2), height - 0.004),
                (0.019, float(y1 - y0), 0.01),
                WOOD,
            )


def panel(scene: Scene, y: float, xa: float, xb: float, za: float, zb: float) -> None:
    levels = np.linspace(za, zb, round((zb - za) / 0.16) + 1)
    for i, (lo, hi) in enumerate(pairwise(levels)):
        scene.box(
            ((xa + xb) / 2, y, float((lo + hi) / 2)),
            (xb - xa, 0.12, float(hi - lo + 0.001)),
            variation(SIDING, (i * 23) % 22 - 11),
        )
        scene.box(((xa + xb) / 2, y, float(lo + 0.004)), (xb - xa, 0.128, 0.015), WOOD)


def surround(scene: Scene, world: World) -> None:
    height = world["station"]["walk_level"]
    # The wide shelter platform meets a narrower forecourt at one shared edge.
    # The separately routed observation walks miss both decks in the plane.
    plank_deck(scene, height, (0, 0.015), (10.45, 2.95))
    plank_deck(scene, height, (0, -2.565), (5.72, 2.21))
    for x in (-1.62, 0.01, 1.64):
        scene.box((x, -2.605, height + 0.003), (0.015, 1.63, 0.008), EDGE)
    for y in (-3.42, -1.79):
        scene.box((0.01, y, height + 0.004), (3.26, 0.015, 0.008), EDGE)

    route = world["forecourt_keys"]
    x, y = route["yellow_square"]
    scene.box((x, y, height + 0.008), (0.34, 0.34, 0.014), (226, 182, 71))
    scene.box((x, y, height + 0.016), (0.16, 0.16, 0.012), (132, 113, 84))
    x, y = route["white_diamond"]
    scene.box((x, y, height + 0.011), (0.27, 0.27, 0.019), (237, 229, 191), tau / 8)
    x, y = route["red_ring"]
    scene.cylinder((x, y, height), (x, y, height + 0.015), 0.20, RED)
    scene.cylinder((x, y, height + 0.016), (x, y, height + 0.018), 0.104, DECK)
    x, y = route["blue_cross"]
    scene.box((x, y, height + 0.008), (0.37, 0.096, 0.014), TEAL)
    scene.box((x, y, height + 0.009), (0.096, 0.37, 0.014), TEAL)

    panel(scene, -1.015, -4.78, 4.78, 0.96, 2.62)
    panel(scene, 1.09, -4.78, 4.78, 0.12, 1.18)
    panel(scene, 1.09, -4.78, 4.78, 2.23, 2.65)
    panel(scene, 1.09, 4.78, 7.95, 0.02, 1.13)
    for x, color in ((-4.65, RED), (0.0, TEAL), (4.65, ZINC)):
        for y in (-1.14, 1.14):
            scene.box((x, y, 1.54), (0.18, 0.16, 2.72), color)
            scene.box((x, y, 0.25), (0.32, 0.28, 0.068), EDGE)
        scene.box((x, 0.0, 2.46), (0.18, 2.36, 0.16), color)
    # The turquoise center mullion continues into the low deck below the window sill.
    station = world["station"]
    bx, by = station["brace_x"], station["brace_y"]
    scene.box((bx, by, 1.40), (0.128, 0.148, 2.44), TEAL)
    scene.box((bx - 0.068, by + 0.071, 1.42), (0.011, 0.021, 2.38), (122, 178, 169))
    for z in (1.22, 1.58, 2.25):
        scene.cylinder((bx - 0.076, by, z), (bx - 0.062, by, z), 0.025, ZINC, 12)

    for y, sign in ((-1.35, -1), (1.35, 1)):
        scene.box((0, y, 2.65), (10.10, 0.14, 0.16), (91, 121, 113))
        scene.put_face(
            [(-5.05, y, 2.74), (5.05, y, 2.74), (5.05, 0, 2.97), (-5.05, 0, 2.97)][
                ::sign
            ],
            COMPOSITE,
        )
        for x in np.arange(-4.8, 5.01, 0.39):
            scene.cylinder((x, y, 2.755), (x, 0, 2.985), 0.020, (128, 120, 101), 8)
    # The red seaward entrance shows a continuous rail frame through both cameras.
    scene.box((-4.65, 0, 0.89), (0.11, 2.60, 1.30), SIDING)
    for z in np.arange(0.35, 1.52, 0.15):
        scene.box((-4.713, 0, float(z)), (0.023, 2.60, 0.017), WOOD)
    scene.box((-4.65, 0, 1.54), (0.19, 2.62, 0.048), RED)
    scene.box((-4.65, 0, 2.23), (0.18, 2.62, 0.11), RED)
    scene.box((4.65, 0, 2.23), (0.18, 2.42, 0.11), ZINC)


def bell(scene: Scene, world: World) -> None:
    station = world["station"]
    y = station["post_y"]
    level = station["walk_level"]
    for index, x in enumerate(station["post_x"]):
        scene.stable = False
        scene.cylinder(
            (x, y, level - 0.012), (x, y, level + 0.010), 0.35, (93, 123, 115)
        )
        scene.cylinder((x, y, level + 0.011), (x, y, level + 0.032), 0.24, ZINC)
        scene.cylinder((x, y, level + 0.031), (x, y, 1.145), 0.083, INK)
        for a in (0.34, 2.43, 4.52):
            cx, cy = x + cos(a) * 0.28, y + sin(a) * 0.28
            scene.cylinder(
                (cx, cy, level + 0.010), (cx, cy, level + 0.028), 0.027, ZINC, 10
            )
        collar_plate(scene, x, y - 0.19, level + 0.21, station["collars"][index])
    scene.stable = False
    index = station["bell_station"]
    x = station["post_x"][index]
    eye = np.array(world["cameras"][3]["eye"])
    # Later opening view leaves absolute depth and size uncalibrated.
    scale = (x - eye[0]) / (-1.9 - eye[0]) if x < 0 else 1.0

    def at(z: float) -> float:
        return float(eye[2] + scale * (z - eye[2]))

    scene.cylinder((x, y, 1.142), (x, y, at(1.243)), 0.081, INK)
    scene.cylinder((x, y, at(1.240)), (x, y, at(1.638)), 0.087 * scale, INK)
    levels = (
        (1.50, 0.348, (112, 76, 36)),
        (1.531, 0.368, (225, 167, 81)),
        (1.580, 0.342, (210, 145, 58)),
        (1.651, 0.283, (195, 129, 54)),
        (1.734, 0.247, BRASS),
        (1.85, 0.207, (216, 156, 72)),
        (1.952, 0.195, (198, 132, 58)),
        (2.00, 0.150, (221, 164, 83)),
        (2.025, 0.085, BRASS),
        (2.062, 0.069, (200, 133, 59)),
    )
    rings = []
    for z, radius, _ in levels:
        rings.append(
            [
                (x + scale * radius * cos(a), y + scale * radius * sin(a), at(z))
                for a in np.linspace(0, tau, 48, endpoint=False)
            ]
        )
    for i, (lower, upper) in enumerate(pairwise(rings)):
        for j in range(len(lower)):
            k = (j + 1) % len(lower)
            scene.put_face([lower[j], lower[k], upper[k], upper[j]], levels[i][2])
    scene.put_face(rings[0][::-1], (104, 65, 34))
    scene.put_face(rings[-1], BRASS)
    scene.cylinder((x, y, at(1.438)), (x, y, at(1.564)), 0.050 * scale, BRASS)


def collar_plate(scene: Scene, x: float, y: float, z: float, count: int) -> None:
    scene.box((x, y, z), (0.55, 0.19, 0.19), INK)
    for dx in np.linspace(-0.18, 0.18, count):
        scene.cylinder((x + dx, y - 0.14, z), (x + dx, y - 0.095, z), 0.044, ZINC)
        scene.cylinder((x + dx, y - 0.147, z), (x + dx, y - 0.14, z), 0.030, PIN_PAINT)


def collar_eyepiece(world: World) -> Scene:
    """A tight view of the fitted shaft connection in its local inspection frame."""
    scene = Scene()
    station = world["station"]
    count = station["collars"][station["bell_station"]]
    scene.box((0, 0.23, 0.92), (1.24, 0.16, 0.88), (56, 64, 60))
    scene.cylinder((0, 0, 0.43), (0, 0, 1.45), 0.12, ZINC)
    scene.box((0, 0.04, 1.18), (0.43, 0.22, 0.11), INK)
    collar_plate(scene, 0, -0.19, 0.97, count)
    for x in (-0.42, 0.42):
        scene.box((x, -0.16, 0.96), (0.13, 0.24, 0.78), INK)
    return scene


def arrow(
    scene: Scene, mid: np.ndarray, u: np.ndarray, width: float, length: float, z: float
) -> None:
    v = np.array((-u[1], u[0]))
    points = [
        mid + 0.43 * length * u,
        mid - 0.37 * length * u + width * v,
        mid - 0.21 * length * u,
        mid - 0.37 * length * u - width * v,
    ]
    scene.put_face([(float(x), float(y), z) for x, y in points], TRAIL)


def strip(
    scene: Scene,
    left: np.ndarray,
    right: np.ndarray,
    lo: float,
    hi: float,
    bottom: float,
    top: float,
    color: RGB,
) -> None:
    edge_l = left[1] - left[0]
    edge_r = right[1] - right[0]
    footprint = (
        right[0] + lo * edge_r,
        right[0] + hi * edge_r,
        left[0] + hi * edge_l,
        left[0] + lo * edge_l,
    )
    scene.prism(
        [(*xy, bottom) for xy in footprint],
        [(*xy, top) for xy in footprint],
        color,
    )


def walk(
    scene: Scene, label: str, points: list[Point], height: float, tags: list[tuple]
) -> None:
    halfwidth = 0.47
    points = np.array(points)
    legs = np.diff(points, axis=0)
    directions = legs / np.linalg.norm(legs, axis=1)[:, None]
    normals = directions[:, [1, 0]] * np.array((-1.0, 1.0))
    bisector = normals[0] + normals[1]
    miter = bisector / np.dot(bisector, normals[0])
    sides = np.array((normals[0], miter, normals[1]))
    for j, (a, b) in enumerate(pairwise(points)):
        d = b - a
        length = np.linalg.norm(d)
        u, v = directions[j], normals[j]
        p = points[j : j + 2]
        offsets = sides[j : j + 2]
        left, right = p + halfwidth * offsets, p - halfwidth * offsets
        strip(scene, left, right, 0.0, 1.0, height - 0.152, height - 0.032, EDGE)
        cuts = np.linspace(0, 1, round(length / 0.17) + 1)
        gap = 0.0038 / length
        for i, (lo, hi) in enumerate(pairwise(cuts)):
            color = variation(DECK, (i * 19) % 23 - 12)
            start = lo if i == 0 else lo + gap
            end = hi if i == len(cuts) - 2 else hi - gap
            strip(scene, left, right, start, end, height - 0.067, height, color)
        strip(
            scene,
            p + 0.044 * offsets,
            p - 0.044 * offsets,
            0.0,
            1.0,
            height + 0.001,
            height + 0.006,
            TRAIL,
        )
        for f in (0.28, 0.67):
            arrow(scene, a + f * d, u, width=0.175, length=0.46, z=height + 0.016)
        for sign in (-1, 1):
            for t in np.arange(0.22, length - 0.15, 0.93):
                cx, cy = a + t * u + 0.40 * sign * v
                scene.cylinder(
                    (cx, cy, height), (cx, cy, height + 0.009), 0.021, EDGE, 8
                )
    for i, (x, y) in enumerate(points):
        if i != 1:
            scene.cylinder(
                (x, y, height - 0.09), (x, y, height + 0.002), 0.46, DECK, 24
            )
        radius = 0.119 if i == 1 else 0.162
        scene.cylinder(
            (x, y, height + 0.008), (x, y, height + 0.022), radius, TRAIL, 24
        )
        if i != 1:
            scene.cylinder(
                (x, y, height + 0.023), (x, y, height + 0.027), 0.071, INK, 24
            )
    x, y = points[0]
    scene.box((x, y + 0.627, height - 0.002), (0.57, 0.45, 0.09), INK)
    tags.append((x, y + 0.627, height + 0.045, label))


def dune(
    scene: Scene,
    x: float,
    y: float,
    rx: float,
    ry: float,
    h: float,
    seed: int,
    color: RGB,
) -> None:
    rng = np.random.default_rng(seed)
    angles = np.linspace(0, tau, 14, endpoint=False)
    edge = [(x + rx * cos(a), y + ry * sin(a), -0.027) for a in angles]
    inside = [
        (x + rx * 0.62 * cos(a), y + ry * 0.62 * sin(a), h * rng.uniform(0.36, 0.75))
        for a in angles
    ]
    peak = (x + 0.13 * rx, y + 0.09 * ry, h)
    for i, a in enumerate(edge):
        j = (i + 1) % len(edge)
        value = variation(color, int(rng.integers(-7, 8)))
        scene.put_face([a, edge[j], inside[j], inside[i]], value)
        scene.put_face([inside[i], inside[j], peak], variation(value, 3))


def beach(scene: Scene) -> None:
    rng = np.random.default_rng(8924)
    coast = [(x, 7.87 + 0.62 * cos(x / 4.3), -0.04) for x in range(-42, 43, 2)]
    for (x0, y0, z0), (x1, y1, z1) in pairwise(coast):
        a = np.linspace(-22, y0, 23)
        b = np.linspace(-22, y1, 23)
        for k in range(len(a) - 1):
            land = [
                (x0, a[k], z0),
                (x1, b[k], z1),
                (x1, b[k + 1], z1),
                (x0, a[k + 1], z0),
            ]
            scene.put_face(land, variation(SAND, int(rng.integers(-5, 6))))
        for k in range(10):
            d0, d1 = 1.23 * k, 1.23 * (k + 1)
            scene.put_face(
                [
                    (x0, y0 + d0, z0),
                    (x1, y1 + d0, z1),
                    (x1, y1 + d1, z1),
                    (x0, y0 + d1, z0),
                ],
                variation(TIDE, 7 - 2 * k + int(rng.integers(-3, 4))),
            )
        scene.put_face(
            [
                (x0, y0, -0.037),
                (x1, y1, -0.037),
                (x1, y1 + 0.11, -0.037),
                (x0, y0 + 0.11, -0.037),
            ],
            (212, 217, 183),
        )
    for i, (x, y, rx, ry, h) in enumerate(
        [
            (-9.25, 6.5, 2.30, 1.15, 0.54),
            (-6.05, 7.15, 1.80, 1.20, 0.43),
            (-0.8, 6.28, 2.45, 1.32, 0.54),
            (1.0, 2.92, 2.35, 1.11, 0.41),
            (6.1, 7.35, 1.85, 1.09, 0.44),
            (12.3, -1.8, 0.80, 1.91, 0.67),
            (-12.3, -3.6, 1.10, 1.95, 0.57),
            (-9.7, -10.2, 4.4, 1.11, 0.62),
            (7.3, -9.6, 3.8, 1.30, 0.58),
            (-1.8, -8.8, 2.41, 1.46, 0.34),
            (-9.3, -2.7, 1.25, 0.63, 0.15),
            (0, -4.87, 1.83, 0.73, 0.22),
            (-7.3, 3.63, 0.97, 0.60, 0.32),
            (7.43, -3.77, 0.50, 0.32, 0.10),
        ]
    ):
        dune(scene, x, y, rx, ry, h, 193 + i, GRASS)
        for j in range(74):
            a, r = rng.uniform(0, tau), rng.uniform(0.12, 0.96)
            px, py = x + r * rx * cos(a), y + r * ry * sin(a)
            z = h * max(0.04, (1 - r) ** 0.68) * 0.77
            tall = rng.uniform(0.07, 0.24)
            for slope in (-1.0, 0.0, 1.0):
                scene.put_face(
                    [
                        (px, py, z),
                        (px + 0.021, py, z),
                        (px + slope * tall * 0.50, py + 0.034, z + tall),
                    ],
                    variation((118, 132, 83), (j * 7) % 36 - 13),
                )
    for i, (x, y) in enumerate(
        (
            (-7.3, -7.05),
            (-8.7, 4.54),
            (-4.89, 6.7),
            (3.6, -7.3),
            (10.4, 0.1),
            (9.7, 7.24),
            (-2.7, 2.95),
        )
    ):
        dune(scene, x, y, 0.34, 0.38, 0.41, i + 4058, (121, 119, 109))


def foreground_details(scene: Scene) -> None:
    rng = np.random.default_rng(197159)
    for i, (x, y, radius) in enumerate(
        (
            (-11.9, 5.8, 1.0),
            (-8.6, 6.3, 0.78),
            (-5.1, 6.2, 0.66),
            (-2.9, 6.8, 0.56),
            (2.3, 5.1, 0.62),
            (5.3, 6.75, 0.55),
            (8.4, 6.88, 0.72),
            (11.7, 3.3, 1.05),
            (-11.65, -2.2, 0.46),
            (-11.1, -7.9, 0.58),
            (-4.72, -7.6, 0.50),
            (3.2, -6.23, 0.44),
            (11.92, -5.94, 0.48),
            (5.72, -0.82, 0.39),
            (2.0, -4.75, 0.55),
        )
    ):
        dune(
            scene, x, y, radius, radius * 0.85, radius * 0.49, 559 + i, (124, 125, 113)
        )
        for j in range(18):
            dx, dy = rng.uniform(-1, 1, 2) * radius * 1.5
            r = rng.uniform(0.027, 0.072)
            dune(scene, x + dx, y + dy, r, r * 0.73, r * 0.37, 995 + j, (147, 143, 124))
    scene.box((-2.86, 6.55, 0.20), (2.21, 0.30, 0.21), (147, 124, 90), 0.19)
    for y in (-7.85, 7.54):
        for x in (-10.80, -7.70, -4.25, 4.25, 7.70, 10.80):
            scene.cylinder((x, y, -0.05), (x, y, 0.53), 0.055, WOOD, 11)
    for i in range(20):
        x = -2.6 + i * 0.28
        scene.cylinder((x, 7.41, 0.41), (x + 0.28, 7.41, 0.42), 0.023, WOOD, 8)
    for x in (-2.63, 0.03, 2.95):
        scene.box((x, 7.41, 0.32), (0.102, 0.104, 0.64), WOOD)


def model(
    world: World, extras: bool
) -> tuple[Scene, list[tuple[float, float, float, str]]]:
    scene = Scene()
    labels = []
    beach(scene)
    if extras:
        foreground_details(scene)
    surround(scene, world)
    bell(scene, world)
    for label, points in world["walks"].items():
        scene.stable = label in "BC"
        walk(scene, label, points, world["station"]["walk_level"], labels)
    return scene, labels
