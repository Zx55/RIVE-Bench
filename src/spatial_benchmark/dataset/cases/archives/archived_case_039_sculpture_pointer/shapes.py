"""Protective sleeve, paired plumb indicators and four spare spoke jigs."""

import math

from .layout import ANCHORS, SPOTS, Color, Mode, Vec2, Vec3, spokes, tip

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


PAVERS = (166, 160, 142)
PARK = (86, 105, 70)
ROOF = (89, 98, 99)
CAP = (133, 139, 131)
STEEL = (63, 74, 70)
BRASS = (191, 145, 73)
RUST = (169, 102, 71)
RED = (174, 66, 55)
PALE = (229, 220, 180)
TILE = (121, 128, 120)
WOOD = (128, 99, 74)
ANCHOR_COLORS = ((48, 125, 125), (214, 190, 126), (173, 112, 70), (92, 100, 105))


def sheet(
    mesh: list[Surface], poly: tuple[Vec2, ...], bottom: float, top: float, color: Color
) -> None:
    lower = tuple((x, y, bottom) for x, y in poly)
    upper = tuple((x, y, top) for x, y in poly)
    mesh.extend(((lower[::-1], color), (upper, color)))
    for k in range(len(poly)):
        j = (k + 1) % len(poly)
        mesh.append(((lower[k], lower[j], upper[j], upper[k]), color))


def span(
    mesh: list[Surface],
    a: Vec2,
    b: Vec2,
    width: float,
    z: float,
    height: float,
    color: Color,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    factor = width / (2 * math.hypot(dx, dy))
    side = -dy * factor, dx * factor
    nodes = (
        (a[0] + side[0], a[1] + side[1]),
        (a[0] - side[0], a[1] - side[1]),
        (b[0] - side[0], b[1] - side[1]),
        (b[0] + side[0], b[1] + side[1]),
    )
    sheet(mesh, nodes, z, z + height, color)


def courtyard(mesh: list[Surface]) -> None:
    box(mesh, (0, 0, -0.139), (20, 19, 0.248), PARK)
    for i in range(-7, 8):
        for j in range(-6, 7):
            delta = ((i * 29 + j * 13) % 9 - 4) * 2
            shade = tuple(c + delta for c in PAVERS)
            box(mesh, (i + 0.5, j + 0.5, -0.019), (0.982, 0.982, 0.034), shade)
    box(mesh, (0, 2.47, 0.47), (12.33, 0.25, 0.94), (120, 116, 102))
    box(mesh, (0, 2.47, 0.954), (12.40, 0.33, 0.084), TILE)


def anchors(mesh: list[Surface]) -> None:
    for index, ((x, y), color) in enumerate(zip(ANCHORS, ANCHOR_COLORS, strict=True)):
        box(mesh, (x, y, 0.185), (0.51, 0.51, 0.37), TILE)
        box(mesh, (x, y, 0.436), (0.50, 0.50, 0.146), color)
        if index in (0, 1):
            offsets = (-0.115, 0.115) if index == 0 else (0.06,)
            paint = PALE if index == 0 else STEEL
            for offset in offsets:
                box(mesh, (x + offset, y, 0.512), (0.052, 0.486, 0.010), paint)
                box(mesh, (x + offset, y - 0.251, 0.435), (0.050, 0.008, 0.141), paint)
                box(mesh, (x - 0.251, y + offset, 0.435), (0.008, 0.050, 0.141), paint)
        if index == 2:
            for offset in (-0.103, 0.103):
                cylinder(
                    mesh,
                    (x - 0.012, y + offset, 0.511),
                    0.043,
                    0.038,
                    0.011,
                    STEEL,
                    sides=20,
                )
                box(mesh, (x - 0.251, y + offset, 0.435), (0.009, 0.085, 0.071), STEEL)
        if index == 3:
            box(mesh, (x, y, 0.516), (0.192, 0.18, 0.013), PALE)


def sculpture_cover(mesh: list[Surface]) -> None:
    for x in (-1.86, 1.86):
        for y in (-1.46, 1.46):
            box(mesh, (x, y, 0.12), (0.45, 0.43, 0.238), TILE)
            box(mesh, (x, y, 1.29), (0.158, 0.158, 2.34), STEEL)
    box(mesh, (0, 0, 2.425), (4.08, 3.25, 0.270), ROOF)
    box(mesh, (0, 0, 2.596), (4.22, 3.30, 0.123), CAP)
    for y in (-1.42, 0, 1.42):
        box(mesh, (0, y, 2.670), (4.25, 0.054, 0.055), ROOF)
    for y in (-1.55, 1.55):
        for x in (-1.79, 1.79):
            cylinder(mesh, (x, y, 2.686), 0.035, 0.031, 0.019, STEEL, sides=16)


def hanging_tabs(mesh: list[Surface], mode: Mode) -> None:
    x, y = tip(mode)
    span(mesh, (0, 0), (x, y), 0.098, 2.43, 0.12, STEEL)
    cylinder(mesh, (0, 0, 1.37), 0.023, 0.023, 1.08, STEEL, sides=16)
    box(mesh, (0, 0, 1.29), (0.18, 0.18, 0.22), BRASS)
    box(mesh, (0, 0, 1.37), (0.19, 0.19, 0.055), PALE)
    cylinder(mesh, (x, y, 1.46), 0.023, 0.023, 0.99, STEEL, sides=16)
    cylinder(mesh, (x, y, 1.212), 0.010, 0.142, 0.264, RED, sides=12)
    cylinder(mesh, (x, y, 1.476), 0.144, 0.118, 0.039, RED, sides=12)
    cylinder(mesh, (x, y, 1.517), 0.043, 0.043, 0.032, ALUMINUM, sides=16)


ALUMINUM = (177, 183, 175)


def arrow(mesh: list[Surface], center: Vec2, vector: Vec2, color: Color) -> None:
    norm = math.hypot(*vector)
    ux, uy = vector[0] / norm, vector[1] / norm
    tx, ty = center[0] + vector[0], center[1] + vector[1]
    base = (tx - 0.25 * ux, ty - 0.25 * uy)
    span(mesh, center, base, 0.107, 0.105, 0.064, color)
    arrowhead = (
        (tx, ty),
        (base[0] - 0.130 * uy, base[1] + 0.130 * ux),
        (base[0] + 0.130 * uy, base[1] - 0.130 * ux),
    )
    sheet(mesh, arrowhead, 0.096, 0.169, color)
    cylinder(mesh, (*center, 0.082), 0.132, 0.132, 0.111, BRASS, sides=24)
    cylinder(mesh, (*center, 0.195), 0.071, 0.071, 0.019, STEEL, sides=22)


def jigs(mesh: list[Surface], mode: Mode) -> None:
    for arm in spokes(mode):
        x, y = SPOTS[arm.place]
        box(mesh, (x, y, 0.025), (2.13, 2.01, 0.051), TILE)
        for dx in (-0.91, 0.91):
            for dy in (-0.85, 0.85):
                cylinder(
                    mesh, (x + dx, y + dy, 0.051), 0.040, 0.036, 0.019, PALE, sides=14
                )
        arrow(mesh, (x, y), arm.direction, arm.color)


def loose_work(mesh: list[Surface]) -> None:
    x, y = 4.91, -3.78
    box(mesh, (x, y, 0.807), (1.43, 0.85, 0.088), WOOD)
    for dx in (-0.60, 0.60):
        for dy in (-0.31, 0.31):
            box(mesh, (x + dx, y + dy, 0.39), (0.084, 0.070, 0.78), STEEL)
    box(mesh, (x + 0.04, y - 0.04, 0.862), (1.01, 0.42, 0.034), STEEL)
    x2, y2 = x + 0.316, y - 0.09
    sheet(
        mesh,
        ((x2 + 0.24, y2), (x2 - 0.20, y2 + 0.16), (x2 - 0.20, y2 - 0.16)),
        0.885,
        0.98,
        RED,
    )
    for dx in (-0.397, 0.42):
        cylinder(
            mesh, (x + dx, y + 0.071, 0.887), 0.040, 0.040, 0.031, ALUMINUM, sides=16
        )
    cylinder(mesh, (x - 0.28, y - 0.075, 0.890), 0.075, 0.075, 0.109, BRASS, sides=24)
    box(mesh, (x + 0.07, y + 0.278, 0.89), (0.38, 0.26, 0.063), (118, 113, 95))
