"""Paving, low and high rail structures, marked carriers, and a park trolley."""

import math

from .layout import BLUE, RED, REGISTERS, Color, Mode, Vec3, panels

Surface = tuple[tuple[Vec3, ...], Color]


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


PALE = (227, 219, 194)
PAVERS = (168, 161, 145)
WOOD = (131, 102, 71)
DARK_WOOD = (80, 72, 56)
IRON = (65, 70, 69)
RUST = (107, 86, 67)
ALUMINUM = (180, 183, 171)
PARK = (82, 101, 72)
BRASS = (169, 138, 72)
PURPLE_STONE = (95, 88, 93)


def paving(mesh: list[Surface]) -> None:
    box(mesh, (-2, -1, -0.136), (21, 19, 0.25), PARK)
    for i in range(-10, 5):
        for j in range(-6, 6):
            tint = ((i * 19 + j * 13) % 7 - 3) * 2
            color = tuple(c + tint for c in PAVERS)
            box(mesh, (i + 0.5, j + 0.5, -0.019), (0.980, 0.980, 0.036), color)


def track(mesh: list[Surface]) -> None:
    for x in range(-17, 9):
        box(mesh, (x * 0.5, 0, 0.045), (0.095, 0.43, 0.070), DARK_WOOD)
    for y in (-0.104, 0.104):
        box(mesh, (-2.15, y, 0.096), (12.5, 0.043, 0.046), RUST)
        box(mesh, (-2.15, y, 0.126), (12.5, 0.033, 0.017), ALUMINUM)
    for x in (-8.30, 3.86):
        box(mesh, (x, 0, 0.118), (0.16, 0.30, 0.13), RUST)
    for y in (-5.06, -3.25, -1.72, -0.57, 0.57, 1.96, 3.79, 4.26):
        for x in (-0.205, 0.205):
            cube_height = 0.79
            box(mesh, (x, y, cube_height / 2), (0.063, 0.093, cube_height), IRON)
        box(mesh, (0, y, 0.787), (0.51, 0.13, 0.105), WOOD)
    for x in (-0.104, 0.104):
        box(mesh, (x, -0.49, 0.861), (0.048, 9.78, 0.055), IRON)
        box(mesh, (x, -0.49, 0.891), (0.039, 9.78, 0.018), ALUMINUM)
    for y in (-5.25, 4.22):
        box(mesh, (0, y, 0.889), (0.29, 0.14, 0.12), IRON)


def registers(mesh: list[Surface]) -> None:
    (lx, ly), (rx, ry) = tuple(tuple(v / 1000 for v in p) for p in REGISTERS)
    box(mesh, (lx, ly, 0.017), (0.259, 0.155, 0.037), BRASS)
    for dx in (-0.059, 0.059):
        box(mesh, (lx + dx, ly, 0.039), (0.023, 0.151, 0.009), IRON)
    box(mesh, (rx, ry, 0.016), (0.278, 0.155, 0.037), PURPLE_STONE)
    cylinder(mesh, (rx + 0.048, ry, 0.036), 0.037, 0.037, 0.013, PALE, sides=18)


def colored_floor(mesh: list[Surface], mode: Mode) -> None:
    for panel in panels(mode):
        x0, x1, y0, y1 = (v / 1000 for v in panel.bounds)
        box(
            mesh,
            ((x1 + x0) / 2, (y1 + y0) / 2, 0.003),
            (x1 - x0, y1 - y0, 0.010),
            panel.color,
        )


def wheel(mesh: list[Surface], x: float, y: float, z: float, vertical: bool) -> None:
    axle: list[Surface] = []
    cylinder(axle, (0, 0, -0.014), 0.034, 0.034, 0.028, IRON, sides=20)
    for face, color in axle:
        if vertical:
            placed = tuple((x + c, y + a, z + b) for a, b, c in face)
        else:
            placed = tuple((x + a, y + c, z + b) for a, b, c in face)
        mesh.append((placed, color))


def rail_cart(mesh: list[Surface], location: float, vertical: bool) -> None:
    if vertical:
        x, y, z = 0, location, 0.904
        base = (0.340, 0.59, 0.050)
        casing = (0.310, 0.495, 0.115)
        color = BLUE
    else:
        x, y, z = location, 0, 0.14
        base = (0.59, 0.337, 0.050)
        casing = (0.495, 0.310, 0.115)
        color = RED
    for offset in (-0.19, 0.19):
        for axis in (-0.104, 0.104):
            dx, dy = (axis, offset) if vertical else (offset, axis)
            wheel(mesh, x + dx, y + dy, z + 0.029 if vertical else z + 0.0285, vertical)
    box(mesh, (x, y, z + 0.039), base, IRON)
    box(mesh, (x, y, z + 0.111), casing, color)
    if vertical:
        for dy in (-0.193, 0.193):
            box(mesh, (x, y + dy, z + 0.174), (0.30, 0.039, 0.023), PALE)
    else:
        for dx in (-0.193, 0.193):
            box(mesh, (x + dx, y, z + 0.174), (0.039, 0.30, 0.023), ALUMINUM)
    cylinder(mesh, (x, y, z + 0.168), 0.052, 0.052, 0.009, PALE, sides=20)


def maintenance_trolley(mesh: list[Surface]) -> None:
    x, y = -6.50, 2.85
    for dx in (-0.273, 0.273):
        for dy in (-0.194, 0.194):
            cylinder(mesh, (x + dx, y + dy, 0.015), 0.087, 0.087, 0.104, IRON, sides=18)
            box(mesh, (x + dx, y + dy, 0.164), (0.071, 0.069, 0.114), ALUMINUM)
    box(mesh, (x, y, 0.247), (0.73, 0.51, 0.086), RED)
    box(mesh, (x, y, 0.298), (0.68, 0.48, 0.063), WOOD)
    cylinder(mesh, (x + 0.08, y - 0.045, 0.331), 0.067, 0.067, 0.021, PALE, sides=20)
    for dy in (-0.165, 0.165):
        box(mesh, (x - 0.327, y + dy, 0.545), (0.049, 0.051, 0.503), IRON)
    box(mesh, (x - 0.327, y, 0.797), (0.063, 0.40, 0.065), IRON)
    box(mesh, (x - 0.41, y + 0.31, 0.032), (0.29, 0.22, 0.047), BRASS)


def scenery(mesh: list[Surface]) -> None:
    # Fixed park details beyond the central carrier tests.
    for x, y, width in ((-8.14, -4.72, 1.08), (-6.48, 4.22, 1.00), (-4.97, 3.72, 0.84)):
        box(mesh, (x, y, 0.18), (0.53, width, 0.36), WOOD)
        for i in range(5):
            dy = (i - 2) * width * 0.158
            cylinder(
                mesh,
                (x + (0.07 if i % 2 else -0.04), y + dy, 0.35),
                0.19,
                0.09,
                0.34,
                (74, 110, 62),
                sides=9,
            )
