"""Pavers, protective covers and waiting café tables."""

import math

from .layout import COVERS, Color, Stage, Table, socket

Vec3 = tuple[float, float, float]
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
    for index in range(sides):
        next_index = (index + 1) % sides
        mesh.append(
            ((lower[index], lower[next_index], upper[next_index], upper[index]), color)
        )


EARTH = (163, 151, 126)
STONE = (182, 175, 156)
SEAM = (139, 136, 127)
LIMESTONE = (194, 184, 155)
TRESTLE = (150, 111, 74)
CANVAS = (201, 196, 174)
CANVAS_DARK = (166, 156, 132)
STEEL = (70, 83, 85)
BRASS = (205, 156, 48)
DARK = (48, 46, 41)
GRASS = (102, 124, 74)
CANOPY_SWATCH = ((191, 189, 164), (172, 191, 171))


def span(
    mesh: list[Surface],
    center: tuple[float, float, float],
    direction: tuple[float, float],
    length: float,
    width: float,
    height: float,
    color: Color,
) -> None:
    x, y, z = center
    dx, dy = direction
    norm = math.hypot(dx, dy)
    ux, uy = dx / norm, dy / norm
    points = tuple(
        (
            x + side * ux * length / 2 - transverse * uy * width / 2,
            y + side * uy * length / 2 + transverse * ux * width / 2,
            z + edge * height / 2,
        )
        for edge in (-1, 1)
        for side, transverse in ((1, 1), (-1, 1), (-1, -1), (1, -1))
    )
    for face in (
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ):
        mesh.append((tuple(points[i] for i in face), color))


def patio(mesh: list[Surface]) -> None:
    box(mesh, (0, 0, -0.14), (46, 46, 0.22), GRASS)
    box(mesh, (0, 0, -0.027), (15.2, 12.7, 0.054), STONE)
    for x in (-6, -3, 0, 3, 6):
        box(mesh, (x, 0, 0.001), (0.067, 12.67, 0.005), SEAM)
    for y in (-6, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6):
        tint = LIMESTONE if y in (0, 3) else SEAM
        box(mesh, (0, y, 0.006), (15.18, 0.045, 0.004), tint)
    for x in (-7, 7):
        box(mesh, (x, 0.1, 0.07), (0.19, 12.3, 0.14), LIMESTONE)
    for x, y in ((-6.9, -4.8), (-7.05, 3.85), (6.95, 4.55), (6.95, -2.8)):
        cylinder(mesh, (x, y, 0.0), 0.35, 0.42, 0.28, (137, 103, 83))
        cylinder(mesh, (x, y, 0.18), 0.17, 0.10, 3.8, (112, 85, 51), 10)
        cylinder(mesh, (x, y, 3.3), 0.58, 0.95, 0.65, GRASS, 11)
        cylinder(mesh, (x, y, 3.92), 0.95, 0.65, 0.66, GRASS, 11)


def shelter(mesh: list[Surface], x: float, y: float, west: bool, tint: Color) -> None:
    width, height = (1.91, 3.17) if west else (2.32, 2.67)
    px, py = width / 2 - 0.12, height / 2 - 0.13
    for dx in (-px, px):
        for dy in (-py, py):
            box(mesh, (x + dx, y + dy, 0.639), (0.05, 0.058, 1.278), STEEL)
            box(mesh, (x + dx, y + dy, 0.035), (0.14, 0.15, 0.07), TRESTLE)
    box(mesh, (x, y, 1.29), (width, height, 0.085), tint)
    for side in (-1, 1):
        box(
            mesh, (x + side * 0.47 * width, y, 1.28), (0.057, height, 0.12), CANVAS_DARK
        )
        box(
            mesh, (x, y + side * 0.48 * height, 1.27), (width, 0.058, 0.12), CANVAS_DARK
        )
    if west:
        box(mesh, (x + px, y - 0.02, 0.66), (0.041, height - 0.065, 1.13), CANVAS_DARK)
    else:
        box(mesh, (x, y - py, 0.64), (width - 0.085, 0.056, 1.15), CANVAS_DARK)


def rail(
    mesh: list[Surface],
    at: tuple[float, float, float],
    line: tuple[float, float],
    mounted: bool,
) -> None:
    x, y, z = at
    span(mesh, (x, y, z), line, 1.46, 0.20, 0.093, STEEL)
    span(mesh, (x, y, z + 0.047), line, 1.40, 0.083, 0.022, (113, 126, 130))
    cylinder(mesh, (x, y, z + 0.057), 0.094, 0.097, 0.037, BRASS)
    tx, ty = (coord / math.hypot(*line) for coord in line)
    for sign in (-1, 1):
        foot_x, foot_y = x + sign * 0.55 * tx, y + sign * 0.55 * ty
        if mounted:
            cylinder(mesh, (foot_x, foot_y, z - 0.083), 0.13, 0.13, 0.052, LIMESTONE)
        cap = (150, 155, 149) if mounted else DARK
        cylinder(mesh, (foot_x, foot_y, z + 0.047), 0.047, 0.047, 0.013, cap)


def planted_socket(mesh: list[Surface], stage: Stage) -> None:
    x, y = socket(stage)
    cylinder(mesh, (x, y, 0.008), 0.107, 0.109, 0.022, BRASS, 22)
    cylinder(mesh, (x, y, 0.030), 0.065, 0.065, 0.003, DARK, 22)
    cylinder(mesh, (x, y, 0.033), 0.038, 0.038, 0.001, (28, 28, 27), 18)


def cafe_table(mesh: list[Surface], table: Table) -> None:
    cx = (table.west + table.east) / 2
    cy = (table.south + table.north) / 2
    width, length = table.east - table.west, table.north - table.south
    box(mesh, (cx, cy, 0.79), (width, length, 0.065), table.color)
    for x in (table.west + 0.116, table.east - 0.116):
        for y in (table.south + 0.117, table.north - 0.117):
            box(mesh, (x, y, 0.381), (0.06, 0.06, 0.76), STEEL)
    for y in (table.south + 0.11, table.north - 0.11):
        box(mesh, (cx, y, 0.74), (width - 0.14, 0.048, 0.048), STEEL)


def square() -> list[Surface]:
    mesh: list[Surface] = []
    patio(mesh)
    for i, (x, y) in enumerate(COVERS):
        shelter(mesh, x, y, i == 0, CANOPY_SWATCH[i])
    bench_x, bench_y = 5.28, 3.67
    box(mesh, (bench_x, bench_y, 0.82), (1.63, 0.88, 0.077), TRESTLE)
    for dx in (-0.69, 0.69):
        for dy in (-0.30, 0.30):
            box(mesh, (bench_x + dx, bench_y + dy, 0.39), (0.10, 0.105, 0.78), TRESTLE)
    rail(mesh, (bench_x, bench_y, 0.902), (-1, 2), False)
    box(mesh, (bench_x - 0.22, bench_y - 0.34, 0.877), (0.40, 0.21, 0.038), CANVAS)
    return mesh
