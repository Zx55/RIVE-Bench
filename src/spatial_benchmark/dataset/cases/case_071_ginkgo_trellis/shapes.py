"""Shared polygon surfaces for the park structure and its fixtures."""

import math

import numpy as np

from .layout import (
    CLAY,
    GLAZED,
    RIBBON,
    WOOD,
    WOOD_DARK,
    Bed,
    Bench,
    Color,
    Trellis,
    Vec3,
)

Polygon = tuple[Vec3, ...]
Surface = tuple[Polygon, Color]
SOIL = (83, 64, 46)
STEEL = (59, 65, 63)
PALE_STONE = (176, 161, 135)
LEAF = (94, 118, 56)
FLOWER = ((209, 170, 54), (180, 103, 121), (228, 214, 175))


def add_vec(left: Vec3, right: Vec3) -> Vec3:
    return tuple(a + b for a, b in zip(left, right))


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
    for index in range(sides):
        next_index = (index + 1) % sides
        mesh.append(
            ((lower[index], lower[next_index], upper[next_index], upper[index]), color)
        )


def rear_brace(mesh: list[Surface], x: float, y: float) -> None:
    a = (x, y + 0.10, 1.94)
    b = (x, y + 0.94, 0.08)
    width = 0.12
    thickness = 0.09
    vertices = (
        add_vec(a, (-width / 2, 0, -thickness)),
        add_vec(a, (width / 2, 0, -thickness)),
        add_vec(b, (width / 2, 0, -thickness)),
        add_vec(b, (-width / 2, 0, -thickness)),
        add_vec(a, (-width / 2, 0, thickness)),
        add_vec(a, (width / 2, 0, thickness)),
        add_vec(b, (width / 2, 0, thickness)),
        add_vec(b, (-width / 2, 0, thickness)),
    )
    for side in (
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ):
        mesh.append((tuple(vertices[vertex] for vertex in side), WOOD_DARK))


def trellis(mesh: list[Surface], arch: Trellis, marked: bool) -> None:
    x, y = arch.center
    for direction, clay in ((-1, arch.left == "clay"), (1, arch.right == "clay")):
        post_x = x + direction * 1.12
        box(mesh, (post_x, y, 1.30), (0.17, 0.18, 2.6), WOOD)
        box(mesh, (post_x, y, 0.09), (0.27, 0.30, 0.18), PALE_STONE)
        rear_brace(mesh, post_x, y)
        box(mesh, (post_x, y + 0.115, 1.83), (0.20, 0.055, 0.22), STEEL)
        box(mesh, (post_x, y + 0.151, 1.88), (0.065, 0.022, 0.050), (135, 139, 133))
        box(mesh, (post_x, y + 0.151, 1.78), (0.065, 0.022, 0.050), (135, 139, 133))
        pot_x = x + direction * 1.54
        pot_y = y - 0.34
        pot_color = CLAY if clay else GLAZED
        cylinder(mesh, (pot_x, pot_y, 0.03), 0.245, 0.34, 0.48, pot_color)
        cylinder(mesh, (pot_x, pot_y, 0.48), 0.35, 0.36, 0.095, pot_color)
        cylinder(mesh, (pot_x, pot_y, 0.58), 0.30, 0.30, 0.008, SOIL)
        for ndx in range(5):
            dx = 0.16 * math.cos(ndx * 2.4)
            dy = 0.15 * math.sin(ndx * 2.4)
            cylinder(mesh, (pot_x + dx, pot_y + dy, 0.57), 0.04, 0.12, 0.17, LEAF, 6)
    box(mesh, (x, y - 0.48, 2.645), (2.76, 1.86, 0.07), WOOD_DARK)
    for roof_x in np.linspace(-1.28, 1.28, 14):
        box(mesh, (x + roof_x, y - 0.48, 2.685), (0.185, 1.92, 0.09), WOOD)
    box(mesh, (x, y - 0.19, 2.61), (2.75, 0.30, 0.14), WOOD_DARK)
    if arch.x == 6:
        tag_x, tag_y = x + 1.12, y + 0.25
        box(mesh, (tag_x, tag_y, 1.69), (0.153, 0.042, 0.054), (165, 36, 28))
        box(
            mesh,
            (tag_x + 0.016, tag_y + 0.026, 1.56),
            (0.075, 0.045, 0.22),
            (190, 50, 35),
        )
    box(mesh, (x, y - 0.37, 2.51), (2.61, 0.09, 0.22), WOOD)
    for direction in (-1, 1):
        for v in range(5):
            fraction = v / 5
            corner_x = x + direction * (1.07 - fraction * 0.53)
            z = 2.06 + 0.285 * math.sin(fraction * math.pi / 2)
            box(mesh, (corner_x, y - 0.08, z), (0.14, 0.22, 2.50 - z), WOOD)
    if marked:
        box(mesh, (x, y - 0.426, 2.415), (0.065, 0.052, 0.073), RIBBON)
        for direction in (-1, 1):
            wing = (
                (x, y - 0.457, 2.42),
                (x + direction * 0.152, y - 0.452, 2.475),
                (x + direction * 0.171, y - 0.445, 2.414),
                (x + direction * 0.150, y - 0.457, 2.384),
            )
            mesh.append((wing, RIBBON))
        left_tail = (
            (x - 0.035, y - 0.45, 2.42),
            (x - 0.065, y - 0.49, 2.15),
            (x - 0.105, y - 0.48, 2.18),
            (x - 0.140, y - 0.48, 2.14),
            (x - 0.123, y - 0.445, 2.42),
        )
        right_tail = (
            (x + 0.05, y - 0.448, 2.42),
            (x + 0.155, y - 0.48, 2.21),
            (x + 0.112, y - 0.50, 2.21),
            (x + 0.083, y - 0.48, 2.17),
            (x - 0.022, y - 0.45, 2.41),
        )
        mesh.extend(((left_tail, RIBBON), (right_tail, RIBBON)))


def bench(mesh: list[Surface], seat: Bench) -> None:
    x, y = seat.front_center
    for offset in (0.085, 0.245, 0.405, 0.565):
        box(mesh, (x, y - offset, 0.48), (1.70, 0.17, 0.09), seat.color)
    for elevation in (0.68, 0.83, 0.98):
        box(mesh, (x, y - 0.70, elevation), (1.74, 0.095, 0.125), seat.color)
    for direction in (-1, 1):
        px = x + direction * 0.67
        box(mesh, (px, y - 0.06, 0.25), (0.095, 0.11, 0.5), STEEL)
        box(mesh, (px, y - 0.65, 0.50), (0.095, 0.10, 0.99), STEEL)
        box(mesh, (px, y - 0.41, 0.69), (0.095, 0.55, 0.08), STEEL)


def bed(mesh: list[Surface], raised_bed: Bed) -> None:
    x, y = raised_bed.center
    width = raised_bed.east - raised_bed.west
    length = raised_bed.north - raised_bed.south
    for xedge in (raised_bed.west + 0.065, raised_bed.east - 0.065):
        box(mesh, (xedge, y, 0.19), (0.13, length, 0.38), PALE_STONE)
    for yedge in (raised_bed.south + 0.065, raised_bed.north - 0.065):
        box(mesh, (x, yedge, 0.19), (width - 0.26, 0.13, 0.38), PALE_STONE)
    box(mesh, (x, y, 0.33), (width - 0.24, length - 0.24, 0.02), SOIL)
    for px in np.linspace(raised_bed.west + 0.20, raised_bed.east - 0.20, 3):
        for py in np.linspace(raised_bed.south + 0.21, raised_bed.north - 0.21, 5):
            cylinder(mesh, (px, py, 0.33), 0.075, 0.12, 0.22, LEAF, 6)
            top = 0.58 + 0.08 * math.sin(px + py)
            color = FLOWER[int((px + 3 * py) * 10) % len(FLOWER)]
            cylinder(mesh, (px, py, 0.49), 0.016, 0.024, top - 0.49, LEAF, 5)
            cylinder(mesh, (px, py, top), 0.047, 0.059, 0.035, color, 6)
