"""Opposed eyelet bays, aligned chase, spare recesses, and physical rules."""

from __future__ import annotations

import math
import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from .layout import WORLD
from .mesh import Point, Surfaces, normalize

DIGITS = {
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "011", "001", "111"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"),
    "7": ("111", "001", "010", "010", "010"),
    "8": ("111", "101", "111", "101", "111"),
    "9": ("111", "101", "111", "001", "111"),
}


def world_for(state: str) -> Record:
    outer = WORLD["outer_span"]
    front, rear = WORLD["true_recesses"].values()
    if state == "deep_front":
        front = WORLD["controls"]["deep_front"]
    elif state == "shallow_rear":
        rear = WORLD["controls"]["shallow_rear"]
    elif state == "short_span":
        outer = WORLD["controls"]["short_span"]
    return {"outer": outer, "front": front, "rear": rear}


def extents(x: float, y: float) -> tuple[float, float]:
    return (x, y) if x < y else (y, x)


def pos(origin: Point, along: Point, across: Point, u: float, v: float) -> Point:
    return tuple(
        a + u * b + v * c for a, b, c in zip(origin, along, across, strict=True)
    )


def tile(
    scene: Surfaces,
    origin: Point,
    along: Point,
    across: Point,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    color: str,
) -> None:
    points = [
        pos(origin, along, across, u, v)
        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    ]
    scene.face(points, color)


def lettering(
    scene: Surfaces, text: str, origin: Point, along: Point, across: Point, size: float
) -> None:
    for i, glyph in enumerate(text):
        for j, row in enumerate(DIGITS[glyph]):
            for k, value in enumerate(row):
                if value == "1":
                    x = (i * 4 + k) * size
                    y = (4 - j) * size
                    tile(
                        scene,
                        origin,
                        along,
                        across,
                        x,
                        x + size * 0.94,
                        y,
                        y + size * 0.94,
                        "554835",
                    )


def ruler(
    scene: Surfaces,
    origin: Point,
    along: Point,
    across: Point,
    length: float,
    major_cm: int,
    pad: float,
    size: float,
) -> None:
    original = scene.section
    scene.section = "Builder scale"
    tile(scene, origin, along, across, 0, length, 0, pad, "d5b66f")
    normal = normalize(np.cross(along, across))
    lifted = tuple(a + 0.0007 * b for a, b in zip(origin, normal, strict=True))
    step = 2 if length < 1 else 5
    for mark in range(0, round(length * 100) + 1, step):
        u = mark / 100
        wide = 0.0022 if mark % major_cm == 0 else 0.001
        lo = 0.67 * pad if mark % major_cm == 0 else 0.81 * pad
        tile(
            scene,
            lifted,
            along,
            across,
            u,
            min(length + 0.0004, u + wide),
            lo,
            pad,
            "655237",
        )
        if mark % major_cm == 0:
            text = str(mark)
            anchor = min(
                max(u - (len(text) * 4 - 1) * size / 2, 0.008),
                length - (len(text) * 4) * size,
            )
            baseline = pos(lifted, along, across, anchor, 0.09 * pad)
            lettering(scene, text, baseline, along, across, size)
    scene.section = original


def ring(scene: Surfaces, center: Point, brass: bool) -> None:
    x, y, z = center
    original = scene.section
    scene.section = f"{original} eyelet"
    r, t = 0.041, 0.009
    color = "ad7d48" if brass else "737778"
    for i in range(22):
        a, b = (math.tau * j / 22 for j in (i, i + 1))
        scene.tube(
            (x, y + r * math.cos(a), z + r * math.sin(a)),
            (x, y + r * math.cos(b), z + r * math.sin(b)),
            t,
            color,
            8,
        )
    scene.section = original


def branch(
    scene: Surfaces,
    outside: float,
    inward: float,
    depth: float,
    lane_y: float,
    height: float,
    true: bool,
    front: bool,
) -> None:
    end = outside + inward * depth
    a, b = extents(outside, end)
    wood, light, trim = "ab8b6a", "bda184", ("7e8a76" if front else "8d7c67")
    side_width = 0.49
    scene.box(
        a, b, lane_y - side_width - 0.09, lane_y - side_width + 0.003, 0.015, 2.19, wood
    )
    scene.box(
        a, b, lane_y + side_width - 0.003, lane_y + side_width + 0.09, 0.015, 2.19, wood
    )
    scene.box(a, b, lane_y - side_width, lane_y + side_width, 0.009, 0.199, light)
    scene.box(a, b, lane_y - side_width, lane_y + side_width, 1.997, 2.191, wood)
    p, q = extents(outside, outside + inward * 0.049)
    for sign in (-1, 1):
        c, d = extents(lane_y + sign * 0.49, lane_y + sign * 0.565)
        scene.box(p, q, c, d, 0.025, 2.18, trim)
        scene.box(p - 0.004, q + 0.004, c + 0.011, d - 0.011, 0.022, 2.178, "948878")
    scene.box(p, q, lane_y - 0.48, lane_y + 0.48, 1.998, 2.169, trim)
    if true:
        c, d = extents(end - inward * 0.007, end + inward * 0.040)
        scene.box(c, d, lane_y - 0.49, lane_y - 0.23, 0.199, 2.0, light)
        scene.box(c, d, lane_y + 0.23, lane_y + 0.49, 0.199, 2.0, light)
        if front:
            low, high = height - 0.116, height - 0.044
            member_z = (height - 0.045, height - 0.015)
        else:
            low, high = height + 0.045, height + 0.119
            member_z = (height + 0.015, height + 0.045)
        c, d = extents(end - inward * 0.060, end - inward * 0.012)
        scene.box(c, d, lane_y - 0.234, lane_y + 0.234, low, high, "9d8269")
        scene.cylinder(
            (end - inward * 0.029, lane_y, (member_z[0] + member_z[1]) / 2),
            0.053,
            member_z[1] - member_z[0],
            "936846",
        )
        edge = height + (-0.041 if front else 0.041)
        scene.tube(
            (end - inward * 0.029, lane_y, member_z[0 if front else 1]),
            (end, lane_y, edge),
            0.014,
            "a77647",
        )
        ring(scene, (end, lane_y, height), True)
    else:
        c, d = extents(end, end + inward * 0.050)
        scene.box(c, d, lane_y - 0.49, lane_y + 0.49, 0.18, 2.0, light)
        scene.box(
            c - 0.019, d + 0.019, lane_y - 0.36, lane_y + 0.32, 0.43, 0.48, "988575"
        )
        for y in (lane_y - 0.13, lane_y + 0.13):
            ring(scene, (end - inward * 0.030, y, 0.571), False)

    # The depth strip and the vertical strip share the builder's scale.
    along = (inward, 0, 0)
    ybase = lane_y + (0.295 if front else 0.403)
    across_y = 1 if front else -1
    ruler(
        scene,
        (outside, ybase, 0.205),
        along,
        (0, across_y, 0),
        depth,
        20,
        0.108,
        0.0087,
    )
    if true:
        xc = end - inward * 0.072
        y0 = lane_y + (0.239 if front else 0.405)
        ruler(
            scene, (xc, y0, 0.021), (0, 0, 1), (0, across_y, 0), 1.83, 20, 0.100, 0.0080
        )
        c, d = extents(y0 + across_y * 0.067, y0 + across_y * 0.097)
        x0, x1 = extents(xc - inward * 0.008, xc + inward * 0.007)
        scene.box(x0, x1, c, d, height - 0.011, height + 0.011, "706052")


def build(config: Record) -> Surfaces:
    outer, fron, rear = (config[k] for k in ("outer", "front", "rear"))
    s = Surfaces()
    s.section = "Surrounding room and cabinet"
    wall, floor, wood = "dbcdb5", "ae9580", "b9a088"
    s.box(-2.6, outer + 2.62, -3.91, 2.18, -0.10, -0.012, floor)
    for i in range(34):
        y = -3.91 + i * 0.18
        limits = [
            -2.6,
            -0.86 + (i % 3) * 0.24,
            0,
            outer,
            outer + 0.44 + (i % 3) * 0.29,
            outer + 2.62,
        ]
        palette = ("bda58d", "bba18b", "c6ae96", "b69b85")
        for j, (x0, x1) in enumerate(zip(limits, limits[1:])):
            s.box(x0 + 0.003, x1, y, y + 0.177, -0.014, 0, palette[(i + j) % 4])
    s.box(0, outer, -0.764, -0.702, 0.003, 2.28, wood)
    s.box(0, outer, 1.996, 2.062, 0.003, 2.28, wall)
    s.box(0, outer, 0.593, 0.878, 0.003, 2.28, wall)
    for x, color in ((0, "7e8a76"), (outer, "8d7c67")):
        s.box(x - 0.024, x + 0.028, -0.817, -0.693, 0.014, 2.28, color)
    s.box(0.01, outer - 0.01, -0.782, -0.763, 0.019, 0.112, "95806d")
    s.box(-0.022, outer + 0.022, -0.799, -0.703, 2.239, 2.302, "9e8b76")
    for x, diff in ((0.018, 0.95), (outer - 0.016, -0.95)):
        s.box(x - 0.013, x + 0.013, -0.784, -0.764, 0.343, 0.456, "947347")
    s.box(-0.059, -0.011, -1.135, -0.753, 0.019, 1.999, "9a866c")
    s.box(outer + 0.011, outer + 0.059, -1.135, -0.753, 0.019, 1.999, "9a866c")
    ruler(s, (0, -0.829, 0.355), (1, 0, 0), (0, 0, 1), outer, 40, 0.092, 0.0079)

    for x0, x1 in ((-2.60, 0), (outer, outer + 2.62)):
        s.box(x0, x1, 2.08, 2.18, 0.003, 2.38, wall)
    s.box(-2.60, -2.51, -1.78, 2.18, 0.003, 2.38, wall)
    s.box(outer + 2.48, outer + 2.62, -1.78, 2.18, 0.003, 2.38, wall)
    s.box(-2.60, outer + 2.62, -4.01, -3.92, 0.009, 2.37, wall)
    s.box(-2.58, outer + 2.60, -3.91, 2.16, 2.307, 2.38, "f0e1c7")

    s.section = "Front ring bay"
    branch(s, 0, 1, fron, 0, WORLD["eye_heights"]["front"], True, True)
    s.section = "Rear ring bay"
    branch(s, outer, -1, rear, 0, WORLD["eye_heights"]["rear"], True, False)
    s.section = "Near spare cubby"
    branch(s, 0, 1, WORLD["decoy_recesses"]["front"], 1.45, 0.57, False, True)
    s.section = "Far spare cubby"
    branch(s, outer, -1, WORLD["decoy_recesses"]["rear"], 1.45, 0.57, False, False)

    # The open chase is clear beneath both support plates and between the y walls.
    s.section = "Clear chase framing"
    left, right = fron, outer - rear
    if left < right:
        s.box(left, right, -0.702, -0.235, 0.003, 2.18, wall)
        s.box(left, right, 0.235, 0.594, 0.003, 2.18, wall)
        s.box(left, right, -0.234, 0.234, 0.003, 0.193, "a9957d")
        s.box(left, right, -0.235, 0.235, 1.998, 2.19, wood)
        for start, direction in ((left, 1), (right, -1)):
            for step in (0.072, 0.384):
                v = start + direction * step
                s.box(v - 0.011, v + 0.011, -0.234, -0.048, -0.004, 2.282, "826d56")
                s.box(v - 0.011, v + 0.011, 0.048, 0.234, -0.004, 2.282, "826d56")
    return s
