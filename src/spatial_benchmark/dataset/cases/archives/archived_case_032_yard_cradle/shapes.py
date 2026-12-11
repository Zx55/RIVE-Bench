"""Construct the visible cradle fitting, docking plates and paved yard."""

import math
from typing import Literal

from .layout import (
    CHASSIS,
    CRADLE_Y,
    CURBS,
    PIN_RADIUS,
    SOCKET_RADIUS,
    Bay,
    Color,
    State,
    Vec2,
    Vec3,
    shoe,
)

Surface = tuple[tuple[Vec3, ...], Color]
Stage = Literal["tipped", "lowered"]


def box(
    mesh: list[Surface],
    center: Vec3,
    size: Vec3,
    color: Color,
) -> None:
    x, y, z = center
    hx, hy, hz = (component / 2 for component in size)
    vertices = (
        (x - hx, y - hy, z - hz),
        (x + hx, y - hy, z - hz),
        (x + hx, y + hy, z - hz),
        (x - hx, y + hy, z - hz),
        (x - hx, y - hy, z + hz),
        (x + hx, y - hy, z + hz),
        (x + hx, y + hy, z + hz),
        (x - hx, y + hy, z + hz),
    )
    for side in (
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ):
        mesh.append((tuple(vertices[vertex] for vertex in side), color))


def cylinder(
    mesh: list[Surface],
    base: Vec3,
    lower_radius: float,
    upper_radius: float,
    height: float,
    color: Color,
    sides: int = 14,
) -> None:
    x, y, z = base
    circle = tuple(
        (math.cos(n * math.tau / sides), math.sin(n * math.tau / sides))
        for n in range(sides)
    )
    lower = tuple(
        (x + lower_radius * dx, y + lower_radius * dy, z) for dx, dy in circle
    )
    upper = tuple(
        (x + upper_radius * dx, y + upper_radius * dy, z + height) for dx, dy in circle
    )
    mesh.append((upper, color))
    mesh.append((lower[::-1], color))
    for index in range(sides):
        next_index = (index + 1) % sides
        mesh.append(
            ((lower[index], lower[next_index], upper[next_index], upper[index]), color)
        )


STEEL = (95, 126, 123)
STEEL_DARK = (61, 89, 91)
CREAM = (236, 222, 168)
TEAL = (38, 119, 123)
ALUMINUM = (179, 187, 181)
RUBBER = (52, 61, 58)
TIMBER = (125, 92, 66)
CONCRETE = (169, 167, 153)
DARK_PAINT = (55, 64, 60)
LIGHT_PAINT = (231, 226, 204)
YARD_POSTS = tuple(
    (x, y, color) for (x, y), color in zip(CURBS, (TEAL, CREAM), strict=True)
)


def prism(
    mesh: list[Surface],
    outline: tuple[Vec2, ...],
    bottom: float,
    top: float,
    color: Color,
) -> None:
    low = tuple((x, y, bottom) for x, y in outline)
    high = tuple((x, y, top) for x, y in outline)
    mesh.append((low[::-1], color))
    mesh.append((high, color))
    for index, corner in enumerate(low):
        after = (index + 1) % len(low)
        mesh.append(((corner, low[after], high[after], high[index]), color))


def cross(
    mesh: list[Surface],
    x: float,
    y: float,
    z: float,
    color: Color,
    length: float,
    stroke: float,
) -> None:
    box(mesh, (x, y, z), (length, stroke, 0.001), color)
    box(mesh, (x, y, z + 0.001), (stroke, length, 0.001), color)


def bearings(mesh: list[Surface], state: State) -> None:
    xmin, xmax, ymin, ymax = shoe(state)[0]
    kx, ky = shoe(state)[1]
    x = (xmin + xmax) / 2
    y = (ymin + ymax) / 2
    box(mesh, (x, y, -0.155), (xmax - xmin, ymax - ymin, 0.13), RUBBER)
    box(mesh, (x, y, -0.214), (xmax - xmin, ymax - ymin, 0.014), (192, 181, 149))
    arm_y = ymax if ky > 0 else ymin
    box(
        mesh,
        (kx, (arm_y + ky) / 2, -0.157),
        (0.12, abs(arm_y - ky) + 0.105, 0.065),
        ALUMINUM,
    )
    cylinder(mesh, (kx, ky, -0.287), PIN_RADIUS, PIN_RADIUS, 0.122, CREAM, sides=24)
    cylinder(mesh, (kx, ky, -0.289), 0.024, 0.034, 0.025, RUBBER, sides=24)


def cradle(mesh: list[Surface], state: State, pose: Stage) -> None:
    parts: list[Surface] = []
    prism(parts, CHASSIS, 0, 0.14, STEEL_DARK)
    prism(parts, CHASSIS, 0.139, 0.17, STEEL)
    clip = ((0.79, 0.45), (1.20, 0.45), (1.20, 0.50), (0.88, 0.82), (0.79, 0.82))
    prism(parts, clip, -0.007, 0.176, CREAM)
    for side in (-1, 1):
        for offset in (-0.45, 0.70):
            cylinder(
                parts,
                (offset, side * 0.70, 0.172),
                0.046,
                0.046,
                0.012,
                ALUMINUM,
                sides=12,
            )
    cross(parts, 0, 0, 0.174, LIGHT_PAINT, 0.25, 0.033)
    cross(parts, 0, 0, -0.004, LIGHT_PAINT, 0.23, 0.032)
    bearings(parts, "opposite-shoe" if state == "opposite-shoe" else "primary")
    for shape, color in parts:
        if pose == "tipped":
            placed = tuple((x, CRADLE_Y - z, 1.19 + y) for x, y, z in shape)
        elif state == "turned-cradle":
            placed = tuple((-x, CRADLE_Y - y, 0.28 + z) for x, y, z in shape)
        else:
            placed = tuple((x, CRADLE_Y + y, 0.28 + z) for x, y, z in shape)
        mesh.append((placed, color))

    if pose == "tipped":
        for x in (-0.90, 0.90):
            box(mesh, (x, CRADLE_Y - 0.19, 0.36), (0.24, 0.74, 0.095), TIMBER)
            for y in (-0.43, 0.094):
                box(mesh, (x, CRADLE_Y + y, 0.15), (0.16, 0.15, 0.33), TIMBER)


def paving(mesh: list[Surface]) -> None:
    box(mesh, (0, -2, -0.12), (17, 18, 0.23), (89, 101, 77))
    for i in range(-4, 5):
        for j in range(-5, 4):
            delta = ((i * 31 + j * 17) % 7 - 3) * 2
            stone = tuple(c + delta for c in CONCRETE)
            box(mesh, (i * 1.63, j * 1.51, -0.015), (1.62, 1.50, 0.03), stone)
    for y in (-8.36, 5.14):
        box(mesh, (0, y, 0.10), (14.50, 0.32, 0.29), (141, 137, 116))


def curbs(mesh: list[Surface]) -> None:
    for index, (x, y, cap) in enumerate(YARD_POSTS):
        box(mesh, (x, y, 0.077), (1.02, 0.46, 0.15), (82, 85, 76))
        box(mesh, (x, y, 0.21), (0.83, 0.32, 0.13), cap)
        if index == 0:
            for offset in (-0.18, 0.18):
                box(mesh, (x + offset, y, 0.28), (0.086, 0.32, 0.022), LIGHT_PAINT)
        else:
            box(mesh, (x + 0.21, y, 0.28), (0.21, 0.32, 0.022), RUBBER)
    for x in (-3.43, 3.43):
        box(mesh, (x, -2.28, 0.06), (0.25, 0.44, 0.12), (139, 137, 121))


def dock(mesh: list[Surface], bay: Bay) -> None:
    x, y = bay.center
    xmin, xmax, ymin, ymax = bay.pad
    sx, sy = bay.socket
    box(mesh, (x, y, 0.04), (2.50, 2.04, 0.075), (125, 130, 126))
    box(mesh, (x, y + 0.95, 0.081), (2.50, 0.13, 0.023), bay.color)
    box(mesh, (x, y, 0.080), (0.075, 0.034, 0.001), LIGHT_PAINT)
    box(mesh, (x, y, 0.081), (0.034, 0.24, 0.001), LIGHT_PAINT)
    box(
        mesh,
        (x + (xmin + xmax) / 2, y + (ymin + ymax) / 2, 0.164),
        (xmax - xmin, ymax - ymin, 0.193),
        bay.color,
    )
    ring_socket(mesh, x + sx, y + sy)


def ring_socket(mesh: list[Surface], x: float, y: float) -> None:
    bore = SOCKET_RADIUS
    outer = bore + 0.040
    outer_base, floor, mouth = 0.082, 0.096, 0.247
    circle = tuple(
        (math.cos(i * math.tau / 40), math.sin(i * math.tau / 40)) for i in range(40)
    )

    def loop(radius: float, height: float) -> tuple[Vec3, ...]:
        return tuple((x + radius * dx, y + radius * dy, height) for dx, dy in circle)

    base = loop(outer, outer_base)
    rim = loop(outer, mouth)
    inside = loop(bore, mouth)
    bottom = loop(bore, floor)
    mesh.extend(((base[::-1], ALUMINUM), (bottom, DARK_PAINT)))
    for i in range(len(circle)):
        j = (i + 1) % len(circle)
        mesh.extend(
            (
                ((base[i], base[j], rim[j], rim[i]), ALUMINUM),
                ((rim[i], rim[j], inside[j], inside[i]), ALUMINUM),
                ((inside[i], inside[j], bottom[j], bottom[i]), DARK_PAINT),
            )
        )
