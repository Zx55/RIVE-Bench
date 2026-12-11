"""The gardens, paved rectangles, and detachable board mesh geometry."""

from __future__ import annotations

import math

from spatial_benchmark.dataset.authoring.spec import Record
from .layout import WORLD
from .mesh import Point, Surfaces


def board_point(specimen: Record, u: float, v: float, z: float) -> Point:
    x, y = specimen["center"]
    a = math.radians(specimen["heading"])
    return (
        x + u * math.cos(a) - v * math.sin(a),
        y + u * math.sin(a) + v * math.cos(a),
        z,
    )


def board_block(
    scene: Surfaces,
    board: Record,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    z0: float,
    z1: float,
    color: str,
) -> None:
    scene.solid(
        [
            board_point(board, u, v, z)
            for z in (z0, z1)
            for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        ],
        color,
    )


def painted_split(scene: Surfaces, board: Record) -> None:
    slash = (
        (-0.462, 0.267),
        (-0.261, 0.183),
        (-0.210, 0.211),
        (-0.166, 0.127),
        (-0.042, 0.097),
    )
    for z in (0.031, -0.079):
        for (a, b), (c, d) in zip(slash, slash[1:]):
            scene.face(
                [
                    board_point(board, a, b, z),
                    board_point(board, c, d, z),
                    board_point(board, c, d + 0.018, z),
                    board_point(board, a, b + 0.023, z),
                ],
                "6a4c36",
            )
    scene.face(
        [
            board_point(board, u, 0.286, z)
            for u, z in (
                (-0.464, -0.079),
                (-0.428, -0.079),
                (-0.392, 0.031),
                (-0.454, 0.031),
            )
        ],
        "674934",
    )


def plank(scene: Surfaces, board: Record) -> None:
    length, width = board["length"], board["width"]
    for i, color in enumerate(("b0926b", "b69a73", "af9068", "a98b65")):
        low = -width / 2 + i * width / 4
        board_block(
            scene,
            board,
            -length / 2,
            length / 2,
            low,
            low + width / 4 - 0.003,
            -0.078,
            0.029,
            color,
        )
    board_block(
        scene, board, -length / 2, length / 2, -0.279, 0.279, -0.076, -0.060, "aa8c67"
    )
    board_block(
        scene, board, -length / 2, length / 2, 0.273, 0.308, 0.024, 0.034, "a98b65"
    )
    board_block(scene, board, -0.44, -0.38, -0.278, 0.278, -0.095, -0.077, "9c7b55")
    board_block(scene, board, 0.38, 0.44, -0.278, 0.278, -0.095, -0.077, "9c7b55")
    original = scene.section
    if board["has_split"]:
        scene.section = f"{original} split"
        painted_split(scene, board)

    scene.section = original
    for a, b in ((-0.564, -0.341), (0.341, 0.564)):
        board_block(scene, board, a, b, -0.345, 0.522, -0.414, -0.081, "a79f87")
    scene.section = f"{original} pin"
    pin_color = "d29851" if board["has_brass_pin"] else "647974"
    board_block(scene, board, 0.101, 0.362, 0.106, 0.299, -0.090, -0.078, pin_color)
    board_block(scene, board, 0.101, 0.362, 0.287, 0.302, -0.089, 0.024, pin_color)
    scene.cylinder(
        board_point(board, 0.232, 0.151, -0.086), 0.068, 0.016, pin_color, sides=24
    )
    scene.cylinder(
        board_point(board, 0.232, 0.151, -0.098), 0.022, 0.010, "675b45", sides=16
    )
    # The return of the underface bracket exposes the same fitting from above.
    collar = "dba34c" if board["has_brass_pin"] else "5e7780"
    seat = "795333" if board["has_brass_pin"] else "414e52"
    board_block(scene, board, 0.165, 0.299, 0.291, 0.309, -0.154, -0.080, pin_color)
    board_block(scene, board, 0.165, 0.299, 0.291, 0.374, -0.154, -0.133, pin_color)
    scene.cylinder(
        board_point(board, 0.232, 0.339, -0.132), 0.052, 0.029, collar, sides=28
    )
    scene.cylinder(
        board_point(board, 0.232, 0.339, -0.114), 0.045, 0.013, collar, sides=24
    )
    scene.cylinder(
        board_point(board, 0.232, 0.339, -0.107), 0.026, 0.009, seat, sides=24
    )
    scene.cylinder(
        board_point(board, 0.232, 0.339, -0.101), 0.020, 0.014, collar, sides=6
    )


def patio(scene: Surfaces, box: list[float], tone: int) -> None:
    x0, x1, y0, y1 = box
    tile_colors = ("bbb6a4", "c5bba8", "b8b09d", "c3b9a4", "aba694")
    shim = 0.00006 * tone
    scene.box(x0, x1, y0, y1, -0.082, 0.010 + shim, "a59e89")
    nx = max(1, round((x1 - x0) / 0.36))
    ny = max(1, round((y1 - y0) / 0.36))
    for i in range(nx):
        for j in range(ny):
            a = x0 + (x1 - x0) * i / nx
            b = x0 + (x1 - x0) * (i + 1) / nx
            c = y0 + (y1 - y0) * j / ny
            d = y0 + (y1 - y0) * (j + 1) / ny
            scene.box(
                a + 0.004,
                b - 0.004,
                c + 0.004,
                d - 0.004,
                0.010 + shim,
                0.022 + shim,
                tile_colors[(tone + i * 4 + j * 3) % 5],
            )


def plant(scene: Surfaces, x: float, y: float, z: float, r: float, seed: int) -> None:
    greens = ("667a49", "788c53", "8e985b", "5a7145", "97a469")
    for i in range(7):
        theta = math.tau * i / 7 + seed * 0.42
        dx, dy = math.cos(theta), math.sin(theta)
        height = r * (0.80 + (i % 3) * 0.25)
        a = (x, y, z)
        b = (x + r * dx, y + r * dy, z + height)
        scene.tube(a, b, 0.010 + 0.018 * r, "617647", 5)
        centers = [
            (b[0] + k * r * 0.25 * dx, b[1] + k * r * 0.25 * dy, b[2] + k * r * 0.13)
            for k in (-1, 1)
        ]
        for cx, cy, cz in centers:
            v = 0.31 * r
            scene.face(
                [
                    (cx - v * dx, cy - v * dy, cz - 0.06 * r),
                    (cx - 0.55 * v * dy, cy + 0.55 * v * dx, cz + 0.04 * r),
                    (cx + v * dx, cy + v * dy, cz + 0.12 * r),
                    (cx + 0.55 * v * dy, cy - 0.55 * v * dx, cz + 0.04 * r),
                ],
                greens[(i + seed) % len(greens)],
            )


def rose_arbor(scene: Surfaces) -> None:
    for x in (-1.974, -1.205):
        for y in (2.79, 3.16):
            scene.box(x - 0.052, x + 0.052, y - 0.045, y + 0.045, 0, 1.61, "6d7761")
    for y in (2.76, 3.19):
        scene.box(-2.04, -1.15, y - 0.03, y + 0.038, 1.57, 1.69, "819079")
    for x in (-1.963, -1.78, -1.604, -1.42, -1.24):
        scene.box(x - 0.032, x + 0.034, 2.72, 3.23, 1.66, 1.73, "89977b")
    for i in range(16):
        x = -1.98 + i * 0.052
        y = 2.77 + (i % 4) * 0.10
        z = 1.70 + (i % 2) * 0.06
        plant(scene, x, y, z, 0.081, i)
        scene.cylinder(
            (x, y, z + 0.09),
            0.046,
            0.026,
            ("bf7580", "c5918c", "8b576c")[i % 3],
            sides=11,
        )


def herb_beds(scene: Surfaces) -> None:
    for x0, x1 in ((-2.01, -1.58), (-1.38, -0.96)):
        scene.box(x0, x1, -3.38, -2.58, 0, 0.24, "a58a65")
        scene.box(x0 + 0.025, x1 - 0.025, -3.35, -2.61, 0.238, 0.248, "6e6044")
        for i in range(5):
            x = (x0 + x1) / 2 + (i % 2) * 0.035
            y = -3.29 + i * 0.154
            plant(scene, x, y, 0.244, 0.119, i)


def compost(scene: Surfaces) -> None:
    for i in range(3):
        x0 = 3.88 + i * 0.41
        x1 = x0 + 0.385
        for j in range(5):
            z = 0.065 + j * 0.121
            scene.box(x0, x1, -2.62, -2.58, z, z + 0.091, "8b7256")
            scene.box(x0, x0 + 0.039, -2.60, -2.02, z, z + 0.091, "8c7558")
        scene.box(x0, x1, -2.63, -2.01, 0.688, 0.74, "777f60")
        scene.box(x0 + 0.13, x1 - 0.11, -2.57, -2.48, 0.739, 0.757, "504d40")


def shed(scene: Surfaces) -> None:
    a, b, c, d = WORLD["shed"]
    scene.box(a, b, c, d, -0.004, 2.02, "94795c")
    for i in range(14):
        y = c + i * (d - c) / 14
        scene.box(b, b + 0.014, y, y + 0.094, 0, 2.02, "aa8c6d")
    scene.box(b + 0.013, b + 0.035, -0.33, 0.32, 0.128, 1.76, "65766b")
    scene.box(b + 0.027, b + 0.049, -0.24, 0.23, 1.02, 1.52, "a5b3a4")
    scene.box(b + 0.045, b + 0.068, 0.212, 0.287, 0.83, 0.89, "716853")
    for x0, x1 in ((a - 0.11, (a + b) / 2), ((a + b) / 2, b + 0.11)):
        middle = (a + b) / 2
        for y0, y1 in ((c - 0.12, d + 0.12),):
            p = [
                (x, y, 2.05 + 0.42 * (1 - abs(x - middle) / ((b - a) / 2 + 0.11)))
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            ]
            scene.face(p, "6c7064")


def glasshouse(scene: Surfaces) -> None:
    x0, x1 = 3.86, 5.55
    y0, y1 = 0.94, 2.94
    top, peak = 1.56, 2.22
    mid = (y0 + y1) / 2
    for x in (x0, x1):
        for y in (y0, mid, y1):
            scene.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, top, "77918a")
    for i in range(5):
        x = x0 + (x1 - x0) * i / 4
        for y in (y0, y1):
            scene.box(x - 0.034, x + 0.034, y - 0.033, y + 0.033, 0.029, top, "6b837b")
        for y in (y0, y1):
            scene.tube((x, y, top), (x, mid, peak), 0.026, "687e76", 7)
    for y in (y0, y1):
        scene.box(x0, x1, y - 0.015, y + 0.015, 0.093, top - 0.03, "a7bdb0")
        scene.box(x0, x1, y - 0.027, y + 0.027, top - 0.035, top + 0.043, "768d81")
        scene.face(
            [(x0, y, top), (x1, y, top), (x1, mid, peak), (x0, mid, peak)], "b9c9b3"
        )
    scene.box(x0 - 0.015, x0 + 0.005, y0, mid - 0.25, 0.13, top, "acc1b0")
    scene.box(x0 - 0.015, x0 + 0.005, mid + 0.25, y1, 0.13, top, "acc1b0")
    scene.box(x0 - 0.018, x0 + 0.009, mid - 0.25, mid + 0.25, 0.13, 1.49, "7c9a89")


def build(state: str) -> Surfaces:
    s = Surfaces()
    s.section = "Ground and drainage channels"
    soil = "a5a381"
    cut_channels = ((-2.77, -2.02, -2.71, -1.48), (-2.27, -1.08, 1.82, 2.589))
    xs = sorted({-6.8, -0.408, *(x for a, b, c, d in cut_channels for x in (a, b))})
    ys = sorted({-4.43, 4.45, *(y for a, b, c, d in cut_channels for y in (c, d))})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            x, y = (x0 + x1) / 2, (y0 + y1) / 2
            if any(a < x < b and c < y < d for a, b, c, d in cut_channels):
                continue
            s.box(x0, x1, y0, y1, -0.48, -0.086, soil)
    s.box(0.408, 6.16, -4.43, 4.45, -0.48, -0.086, "a1a081")
    s.box(-0.408, 0.408, -4.38, 4.42, -0.50, -0.425, "7d8371")
    for i in range(40):
        y = -4.35 + i * 0.218
        s.box(
            -0.438,
            -0.401,
            y,
            y + 0.213,
            -0.42,
            -0.03,
            ("9c9784", "aba48b", "938f7c")[i % 3],
        )
        s.box(
            0.401,
            0.438,
            y,
            y + 0.213,
            -0.42,
            -0.03,
            ("a09b83", "b0a88e", "968f7c")[i % 3],
        )
    for x0, x1, y0, y1 in cut_channels:
        s.box(x0, x1, y0, y1, -0.472, -0.421, "83816f")
        # The soil outside these branches is never part of the walking graph.
        s.box(x0 - 0.044, x0, y0, y1, -0.43, -0.016, "b0a88d")
        s.box(x1, x1 + 0.040, y0, y1, -0.43, -0.016, "ac9f83")
    s.section = "Paving"
    for i, (name, bounds) in enumerate(WORLD["paths"].items()):
        if state == "broken_arbor" and name == "arbor_apron":
            bounds = [bounds[0], bounds[1], 3.16, bounds[3]]
        patio(s, bounds, i)
    if state == "connected_stub":
        patio(s, [0.894, 1.501, -0.61, -0.23], 7)

    for name, board in WORLD["boards"].items():
        s.section = f"{name} bridge"
        if state == "swapped_pins" and name in ("main", "herbs"):
            board = board | {"has_brass_pin": not board["has_brass_pin"]}
        plank(s, board)
    s.section = "Potting shed"
    shed(s)
    s.section = "Rose arbor"
    rose_arbor(s)
    s.section = "Herb beds"
    herb_beds(s)
    s.section = "Greenhouse"
    glasshouse(s)
    s.section = "Compost bays"
    compost(s)
    s.section = "Central planters"

    s.box(-4.0, -3.68, -1.79, 1.12, -0.001, 0.217, "b0a58f")
    s.box(-4.0, -3.68, -1.79, 1.12, 0.217, 0.244, "716648")
    for i in range(11):
        plant(s, -3.83, -1.65 + i * 0.26, 0.245, 0.127, i)
    for y in (-3.63, -0.77, 2.28, 3.85):
        x = 0.60 if y < 0 else -0.75
        plant(s, x, y, -0.079, 0.173, 5)
    s.cylinder((0.820, -1.126, 0.121), 0.222, 0.413, "9f7357", rim_radius=0.258)
    s.cylinder((0.820, -1.126, 0.342), 0.220, 0.025, "665c46")
    plant(s, 0.820, -1.126, 0.338, 0.218, 9)
    return s


def reference_camera(board: Record) -> Record:
    return {
        "position": board_point(board, 0.018, 0.512, -0.335),
        "look_at": board_point(board, -0.022, 0.180, -0.026),
        "vertical_fov": 78,
    }
