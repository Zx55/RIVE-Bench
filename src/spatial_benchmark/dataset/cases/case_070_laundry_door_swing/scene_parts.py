"""Metric mesh surfaces for the two residential service rooms and common hall."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

Point = tuple[float, float, float]


def normalize(vector: np.ndarray) -> np.ndarray:
    return vector / np.linalg.norm(vector)


def door_point(door: dict[str, Any], along: float, offset: float, z: float) -> Point:
    x, y = door["hinge"]
    angle = math.radians(door["open_degrees"])
    c, s = math.cos(angle), math.sin(angle)
    return x + along * c + offset * s, y - along * s + offset * c, z


class Scene:
    def __init__(self: Scene) -> None:
        self.faces: list[tuple[list[Point], str, str]] = []
        self.section = "Architecture"

    def face(self: Scene, points: list[Point], color: str) -> None:
        self.faces.append((points, color, self.section))

    def solid(self: Scene, points: list[Point], color: str) -> None:
        for indices in [
            (0, 3, 2, 1),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
            (4, 5, 6, 7),
        ]:
            self.face([points[index] for index in indices], color)

    def box(
        self: Scene,
        x0: float,
        x1: float,
        y0: float,
        y1: float,
        z0: float,
        z1: float,
        color: str,
    ) -> None:
        self.solid(
            [
                (x, y, z)
                for z in (z0, z1)
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            ],
            color,
        )

    def cylinder(
        self: Scene,
        axis_center: Point,
        radius: float,
        length: float,
        color: str,
        axis: str = "z",
        sides: int = 32,
        rim_radius: float | None = None,
    ) -> None:
        x, y, z = axis_center

        def point(phi: float, h: float, r: float) -> Point:
            a, b = r * math.cos(phi), r * math.sin(phi)
            return (x + h, y + a, z + b) if axis == "x" else (x + a, y + b, z + h)

        phi = [math.tau * i / sides for i in range(sides)]
        low = [point(angle, -length / 2, radius) for angle in phi]
        high = [point(angle, length / 2, rim_radius or radius) for angle in phi]
        self.face(list(reversed(low)), color)
        self.face(high, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], color)

    def tube(
        self: Scene, a: Point, b: Point, radius: float, color: str, sides: int = 10
    ) -> None:
        begin, end = np.asarray(a), np.asarray(b)
        direction = normalize(end - begin)
        tangent = normalize(
            np.cross(direction, [1, 0, 0] if abs(direction[0]) < 0.8 else [0, 1, 0])
        )
        bitangent = np.cross(direction, tangent)

        rings = []
        for endpoint in (begin, end):
            ring = []
            for i in range(sides):
                phi = math.tau * i / sides
                ring.append(
                    tuple(
                        endpoint
                        + radius * (math.cos(phi) * tangent + math.sin(phi) * bitangent)
                    )
                )
            rings.append(ring)
        low, high = rings
        self.face(low, color)
        self.face(high, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], color)

    def door_box(
        self: Scene,
        door: dict[str, Any],
        lo: float,
        hi: float,
        near: float,
        far: float,
        z0: float,
        z1: float,
        color: str,
    ) -> None:
        self.solid(
            [
                door_point(door, d, q, z)
                for z in (z0, z1)
                for d, q in ((lo, near), (hi, near), (hi, far), (lo, far))
            ],
            color,
        )


def scene_for(
    world: dict[str, Any], control: str = "base", plan: bool = False
) -> Scene:
    s = Scene()
    doors, furniture = world["doors"], world["furniture"]
    ivory = "e5d9c3"
    wall = "e8dec6"
    timber = ["bca385", "b89e81", "b49a7d", "c5ad92", "c2a68c", "c9af96"]
    s.section = "Oak floor"
    s.box(-3.35, 3.71, -4.20, 0.02, -0.12, -0.012, "9f8469")
    for i in range(34):
        x = -3.34 + i * 0.205
        limits = [
            -4.20,
            -3.81 + (i % 4) * 0.35,
            -2.45 + (i % 4) * 0.22,
            -1.12 + (i % 4) * 0.22,
            0.02,
        ]
        for j, (y0, y1) in enumerate(zip(limits, limits[1:])):
            s.box(
                x,
                x + 0.202,
                y0 + 0.003,
                y1,
                -0.013,
                0,
                timber[(5 * i + j * 3 + (i * j) % 7) % 6],
            )
    s.section = "Porcelain floor"
    s.box(-3.34, 2.79, 0.02, 2.56, -0.065, 0.002, "93877d")
    for i in range(21):
        for j in range(9):
            x, y = -3.40 + i * 0.296, 0.01 + j * 0.292
            tile = ["c3b7a2", "c9bea9", "cec3ac", "d1c6b0"][(i * 7 + j * 5) % 4]
            s.box(x, x + 0.29, y, y + 0.284, -0.004, 0.004, tile)

    s.section = "Plaster walls"
    s.box(-3.34, -1.68, -0.02, 0.17, 0, 2.104, wall)
    s.box(-0.72, 0.82, -0.02, 0.17, 0, 2.104, wall)
    s.box(1.78, 2.79, -0.02, 0.17, 0, 2.104, wall)
    s.box(-3.34, 2.79, -0.02, 0.17, 2.104, 2.70, wall)
    s.box(-3.35, 3.73, -4.5, 2.62, 2.699, 2.78, "efebe3")
    s.box(-3.34, -3.21, -4.20, 2.56, 0, 2.70, wall)
    s.box(-0.61, -0.48, 0.04, 2.56, 0, 2.70, "dcd5c0")
    s.box(-3.34, 2.79, 2.49, 2.61, 0, 2.70, "dcd5c0")
    s.box(2.66, 2.79, 0.13, 2.56, 0, 2.70, "dcd5c0")
    s.box(3.60, 3.72, -1.41, -0.02, 0, 2.70, wall)
    s.box(2.66, 3.72, -0.12, -0.02, 0, 2.70, wall)
    s.box(3.60, 3.72, -4.20, -2.99, 0, 2.70, wall)
    s.box(-3.21, 1.84, -4.22, -4.09, 0, 2.70, wall)
    s.box(3.16, 3.72, -4.22, -4.09, 0, 2.70, wall)

    for x0, x1 in [(-3.31, -1.74), (-0.66, 0.76), (1.84, 2.78)]:
        s.box(x0, x1, -0.048, -0.02, 0.008, 0.105, "e9e0cf")
    s.box(-3.21, -3.186, -4.09, -0.02, 0.008, 0.105, "e9e0cf")

    for name, door in doors.items():
        s.section = f"{name.capitalize()} doorway"
        hx, _ = door["hinge"]
        w = door["width"]
        for x0, x1, front in ((hx - 0.06, hx, -0.034), (hx + w, hx + w + 0.06, -0.063)):
            s.box(x0, x1, front, 0.197, 0, 2.045, ivory)
            s.box(x0 + 0.015, x1 - 0.009, front - 0.003, 0.201, 0, 2.043, "eee4d2")
        s.box(hx - 0.065, hx + w + 0.065, -0.068, 0.203, 2.045, 2.12, ivory)
        s.box(hx - 0.014, hx + 0.013, -0.006, 0.174, 0.008, 2.045, "dbcdb6")
        s.box(hx + w - 0.012, hx + w + 0.014, -0.006, 0.173, 0.008, 2.045, "dbcdb6")
        s.box(hx, hx + w, -0.072, 0.146, 0.001, 0.016, "9a846c")
        s.section = f"{name.capitalize()} moving leaf"
        half = door["thickness"] / 2
        s.door_box(door, 0, 0.10, -half, half, 0.033, 2.04, ivory)
        s.door_box(door, w - 0.10, w, -half, half, 0.033, 2.04, ivory)
        s.door_box(door, 0.10, w - 0.10, -half, half, 0.033, 0.19, ivory)
        s.door_box(door, 0.10, w - 0.10, -half, half, 0.93, 1.11, ivory)
        s.door_box(door, 0.10, w - 0.10, -half, half, 1.92, 2.04, ivory)
        s.door_box(door, 0.10, w - 0.10, -0.015, 0.015, 0.19, 0.93, "c3b7a0")
        s.door_box(door, 0.135, w - 0.135, -0.017, 0.017, 0.229, 0.89, "d8cdb7")
        if door["upper_panel"] == "reeded_glass":
            for i in range(26):
                d = 0.10 + i * (w - 0.20) / 26
                tint = ("a4c3c1", "b4cbc4", "96b5b3")[(i * 5 + (i // 4)) % 3]
                s.door_box(
                    door, d, d + (w - 0.20) / 26, -0.016, 0.016, 1.11, 1.92, tint
                )
                s.door_box(door, d, d + 0.003, -0.017, 0.017, 1.11, 1.92, "d2ded0")
        else:
            s.door_box(door, 0.10, w - 0.10, -0.015, 0.015, 1.11, 1.92, "c3b7a0")
            s.door_box(door, 0.135, w - 0.135, -0.017, 0.017, 1.15, 1.883, "d8cdb7")

        for height in (0.255, 1.05, 1.83):
            s.box(
                hx - 0.041,
                hx - 0.002,
                -0.039,
                -0.029,
                height - 0.033,
                height + 0.033,
                "9b845e",
            )
            s.cylinder((hx, -0.04, height), 0.020, 0.083, "9b845e", sides=16)
        for sign in (-1, 1):
            s.door_box(
                door,
                w - 0.069,
                w - 0.024,
                sign * 0.022 - 0.003,
                sign * 0.022 + 0.003,
                0.966,
                1.048,
                "927958",
            )
            a = door_point(door, w - 0.048, sign * 0.023, 1.02)
            b = door_point(door, w - 0.048, sign * 0.081, 1.02)
            c = door_point(door, w - 0.154, sign * 0.084, 1.02)
            s.tube(a, b, 0.014, "aa9169")
            s.tube(b, c, 0.014, "aa9169")

    for shift in (0, 2.5):
        if (shift == 0) != (control == "rooms"):
            s.section = "Front-loading washer"
            s.box(-2.98 + shift, -2.29 + shift, 0.67, 1.34, 0.02, 0.91, "e7e7de")
            s.box(-2.294 + shift, -2.278 + shift, 0.685, 1.325, 0.76, 0.886, "c2c5bc")
            s.cylinder((-2.273 + shift, 0.999, 0.46), 0.268, 0.031, "d1d3c8", "x")
            s.cylinder((-2.250 + shift, 0.999, 0.46), 0.232, 0.025, "384244", "x")
            s.cylinder((-2.231 + shift, 0.999, 0.46), 0.184, 0.021, "728585", "x")
            s.cylinder((-2.217 + shift, 0.983, 0.427), 0.138, 0.011, "56696d", "x")
            s.box(-2.276 + shift, -2.266 + shift, 0.765, 1.03, 0.813, 0.853, "4d6260")
            s.cylinder(
                (-2.259 + shift, 1.197, 0.821), 0.045, 0.043, "e2ded0", "x", sides=20
            )
            s.box(-2.97 + shift, -2.30 + shift, 0.67, 1.34, 0.912, 0.934, "f4efe6")
        else:
            s.section = "Utility sink"
            s.box(-2.95 + shift, -2.30 + shift, 0.67, 1.34, 0.018, 0.82, "bdb5a6")
            s.box(-2.98 + shift, -2.26 + shift, 0.64, 1.37, 0.82, 0.884, "ecede5")
            s.box(-2.83 + shift, -2.49 + shift, 0.76, 1.24, 0.884, 0.897, "aaafaa")
            s.tube(
                (-2.86 + shift, 1.00, 0.887),
                (-2.86 + shift, 1.00, 1.115),
                0.028,
                "a8ada9",
            )
            s.tube(
                (-2.86 + shift, 1.00, 1.115),
                (-2.72 + shift, 1.00, 1.105),
                0.031,
                "a8ada9",
            )

    xo, yo = furniture["oak_stool"]["axis"]
    xh, yh = furniture["wicker_hamper"]["axis"]
    if control == "furniture":
        (xo, yo), (xh, yh) = (xh, yh), (xo, yo)
    elif control == "clear_stool":
        xo, yo = world["control_stool_axis"]
    r_o = furniture["oak_stool"]["radius"]
    r_h = furniture["wicker_hamper"]["radius"]
    s.section = "Oak stool"
    s.cylinder((xo, yo, 0.445), r_o, 0.049, "b47b4b")
    s.cylinder((xo, yo, 0.474), r_o - 0.012, 0.010, "c78f5e")
    for dx, dy in ((-0.10, -0.10), (0.10, -0.10), (-0.10, 0.10), (0.10, 0.10)):
        s.tube(
            (xo + 1.18 * dx, yo + 1.18 * dy, 0.012),
            (xo + dx, yo + dy, 0.432),
            0.024,
            "a46c3f",
        )
    s.tube((xo - 0.11, yo - 0.11, 0.18), (xo + 0.11, yo - 0.11, 0.18), 0.017, "ac7446")
    s.tube((xo + 0.11, yo + 0.11, 0.18), (xo - 0.11, yo + 0.11, 0.18), 0.017, "ac7446")
    s.section = "Wicker hamper"
    s.cylinder((xh, yh, 0.285), r_h - 0.032, 0.56, "b08958", rim_radius=r_h - 0.010)
    for i in range(23):
        h = 0.021 + i * 0.024
        r = r_h - 0.025 + 0.02 * (i / 22)
        s.cylinder(
            (xh, yh, h), r, 0.012, ["b99061", "c6a373", "a5825c"][i % 3], sides=32
        )
    for i in range(48):
        t = math.tau * i / 48
        c, d = math.cos(t), math.sin(t)
        s.tube(
            (xh + (r_h - 0.028) * c, yh + (r_h - 0.028) * d, 0.03),
            (xh + (r_h - 0.007) * c, yh + (r_h - 0.007) * d, 0.54),
            0.006,
            "ab865c",
            6,
        )
    s.cylinder((xh, yh, 0.568), r_h, 0.045, "c6a673")
    s.cylinder((xh, yh, 0.591), r_h - 0.020, 0.011, "cbb083")
    s.tube((xh - 0.062, yh, 0.604), (xh + 0.062, yh, 0.604), 0.014, "a37e57")

    xc, yc = furniture["coat_stand"]["axis"]
    r_c = furniture["coat_stand"]["radius"]
    s.section = "Coat stand"
    s.cylinder((xc, yc, 0.047), r_c, 0.086, "644a35")
    s.cylinder((xc, yc, 0.91), 0.026, 1.78, "755b40", sides=20)
    for i in range(4):
        t = math.tau * i / 4 + 0.30
        c, d = math.cos(t), math.sin(t)
        s.tube((xc, yc, 1.53), (xc + 0.17 * c, yc + 0.17 * d, 1.74), 0.016, "775d41")
        s.tube(
            (xc + 0.17 * c, yc + 0.17 * d, 1.74),
            (xc + 0.19 * c, yc + 0.19 * d, 1.83),
            0.015,
            "775d41",
        )

    if not plan:
        s.section = "Side entry furnishings"
        s.box(3.27, 3.58, -4.09, -3.27, 0.025, 0.96, "78917b")
        s.box(3.22, 3.60, -4.13, -3.24, 0.96, 1.012, "a88a65")
        s.box(3.265, 3.276, -4.06, -3.30, 0.57, 0.92, "6c806f")
        s.box(3.249, 3.272, -3.75, -3.61, 0.81, 0.83, "b49665")
        s.box(1.79, 2.96, -3.98, -3.51, 0.003, 0.022, "746d59")
        for i in range(15):
            xx = 1.81 + i * 0.075
            s.box(xx, xx + 0.013, -3.95, -3.54, 0.022, 0.025, "867d64")
        s.cylinder(
            (3.415, -3.77, 1.10), 0.090, 0.176, "ad7357", rim_radius=0.103, sides=16
        )
        s.box(1.84, 3.16, -4.49, -4.35, 0.0, 2.53, "a69f85")
        s.box(2.08, 2.94, -4.348, -4.337, 0.01, 2.12, "778776")
        s.box(2.17, 2.83, -4.335, -4.328, 1.08, 1.94, "8fa59c")
    return s
