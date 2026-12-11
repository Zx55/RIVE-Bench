"""Weather booth, receiving screen, front-wall aperture, and fixed light fixtures."""

import math

from .layout import (
    AMBER_SPOT_RADIUS_MM,
    AMBER_CART,
    APERTURE_RADIUS_MM,
    BAND_MM,
    LAMP_Z,
    RAIL_X,
    SCREEN_DEPTH_MM,
    Color,
    Lamp,
    Vec3,
)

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


PAVING = (171, 165, 144)
JOINT = (113, 114, 104)
WALL = (131, 125, 109)
IRON = (61, 72, 68)
WALNUT = (108, 83, 64)
SCREEN = (105, 116, 113)
GLASS_CREAM = (180, 191, 177)
BAND = (75, 174, 118)
TURQUOISE = (60, 132, 143)
COPPER = (187, 132, 96)
PARK = (83, 105, 66)
ROOF = (117, 105, 84)
AMBER_TEST = (255, 222, 108)


def disk_xz(
    mesh: list[Surface], x: float, y: float, z: float, radius: float, color: Color
) -> None:
    outline = tuple(
        (
            x + radius * math.cos(i * math.tau / 40),
            y,
            z + radius * math.sin(i * math.tau / 40),
        )
        for i in range(40)
    )
    mesh.append((outline, color))


def yard(mesh: list[Surface]) -> None:
    box(mesh, (0, 1, -0.125), (19, 24, 0.24), PARK)
    for j in range(-5, 12):
        for i in range(-5, 6):
            tone = ((i * 19 + j * 31) % 7 - 3) * 2
            color = tuple(c + tone for c in PAVING)
            box(mesh, (i + 0.5, j + 0.5, -0.02), (0.985, 0.985, 0.04), color)
    for side in (-1, 1):
        box(mesh, (side * 4.72, 5.24, 0.048), (0.16, 10.44, 0.115), WALL)


def booth(mesh: list[Surface]) -> None:
    box(mesh, (0, -0.16, 0.75), (5.05, 0.32, 1.50), WALL)
    box(mesh, (0, -0.16, 2.59), (5.05, 0.32, 0.98), WALL)
    box(mesh, (0, -3.21, 3.52), (5.36, 6.42, 0.23), ROOF)
    for sign in (-1, 1):
        box(mesh, (sign * 2.50, -2.94, 1.73), (0.14, 5.91, 3.46), WALL)
    for x, color in zip(RAIL_X, (TURQUOISE, COPPER), strict=True):
        box(mesh, (x, -1.08, 0.05), (0.17, 3.15, 0.10), color)
        box(mesh, (x, 0.64, 0.12), (0.27, 1.02, 0.25), color)
        box(mesh, (x, -2.49, 1.61), (0.125, 0.147, 2.30), color)
    for z in (0.46, 2.76):
        box(mesh, (0, -2.4, z), (4.64, 0.13, 0.105), WALNUT)


def porch(mesh: list[Surface]) -> None:
    for x, y in ((-1.68, 0.51), (1.24, 0.51), (-1.68, 6.74), (1.03, 6.74)):
        box(mesh, (x, y, 1.83), (0.15, 0.15, 3.66), WALNUT)
        box(mesh, (x, y, 0.13), (0.29, 0.29, 0.26), WALL)
    box(mesh, (-0.285, 3.74, 3.76), (3.19, 6.78, 0.18), ROOF)
    for x in (-1.79, -0.37, 1.22):
        box(mesh, (x, 3.74, 3.864), (0.092, 6.82, 0.067), WALNUT)


def tracing_screen(mesh: list[Surface]) -> None:
    box(mesh, (0, -2.401, 1.61), (4.58, 0.002, 2.20), SCREEN)
    for x, direction in zip(BAND_MM, (-1, 1), strict=True):
        box(
            mesh,
            (x / 1000 + direction * 0.026, -2.43, 1.61),
            (0.052, 0.008, 2.19),
            BAND,
        )


def fixture(mesh: list[Surface], lamp: Lamp, test: bool = False) -> None:
    x, y = lamp.x / 1000, lamp.depth / 1000
    if test:
        box(mesh, (x, y, 0.10), (0.65, 0.59, 0.20), WALL)
        box(mesh, (x, y, 0.205), (0.57, 0.50, 0.036), IRON)
        for dx in (-0.227, 0.227):
            for dy in (-0.200, 0.200):
                cylinder(
                    mesh, (x + dx, y + dy, 0.22), 0.030, 0.028, 0.018, (177, 172, 154)
                )
    else:
        cylinder(mesh, (x, y, 0), 0.30, 0.29, 0.16, WALL, sides=24)
    cylinder(mesh, (x, y, 0.17), 0.066, 0.061, 1.42, IRON, sides=14)
    cylinder(mesh, (x, y, 1.575), 0.108, 0.108, 0.114, IRON, sides=16)
    cylinder(mesh, (x, y, 1.660), 0.113, 0.115, 0.247, lamp.color, sides=24)
    cylinder(mesh, (x, y, 1.896), 0.235, 0.18, 0.086, lamp.color, sides=24)
    cylinder(mesh, (x, y, 1.983), 0.114, 0.114, 0.018, WALL, sides=24)


def cart(mesh: list[Surface]) -> None:
    x, y = AMBER_CART.x / 1000, AMBER_CART.depth / 1000
    box(mesh, (x, y, 0.37), (0.78, 0.58, 0.071), IRON)
    box(mesh, (x, y, 0.98), (0.78, 0.58, 0.079), WALNUT)
    for dx in (-0.335, 0.335):
        for dy in (-0.235, 0.235):
            box(mesh, (x + dx, y + dy, 0.55), (0.04, 0.046, 0.72), IRON)
            # The close photo sees these four casters beneath the bench base.
            cylinder(mesh, (x + dx, y + dy, 0.012), 0.081, 0.081, 0.098, IRON, sides=18)
            cylinder(
                mesh,
                (x + dx, y + dy, 0.113),
                0.036,
                0.036,
                0.068,
                (147, 147, 131),
                sides=12,
            )
    box(mesh, (x, y - 0.30, 1.03), (0.32, 0.050, 0.037), IRON)
    cylinder(mesh, (x, y, 1.02), 0.16, 0.16, 0.09, IRON, sides=18)
    cylinder(mesh, (x, y, 1.10), 0.049, 0.049, 0.43, IRON, sides=16)
    cylinder(mesh, (x, y, 1.52), 0.12, 0.115, 0.32, AMBER_CART.color, sides=24)
    cylinder(mesh, (x, y, 1.82), 0.17, 0.255, 0.16, AMBER_CART.color, sides=24)
    box(mesh, (x - 0.28, y + 0.04, 1.075), (0.113, 0.21, 0.11), (137, 99, 89))


def aperture_wall(mesh: list[Surface], center_x: float) -> None:
    half_thickness = 0.0006
    radius = APERTURE_RADIUS_MM / 1000
    sides = 96
    corner_angles = tuple(
        math.atan2(z - LAMP_Z, x - center_x) % math.tau
        for x in (-2.525, 2.525)
        for z in (1.5, 2.1)
    )
    angles = sorted((*corner_angles, *(i * math.tau / sides for i in range(sides))))
    hole_low, hole_high, edge_low, edge_high = [], [], [], []
    for angle in angles:
        dx, dz = math.cos(angle), math.sin(angle)
        x_limit = (
            (2.525 - center_x) / dx
            if dx > 1e-8
            else ((-2.525 - center_x) / dx if dx < -1e-8 else math.inf)
        )
        z_limit = (
            (2.1 - LAMP_Z) / dz
            if dz > 1e-8
            else ((1.5 - LAMP_Z) / dz if dz < -1e-8 else math.inf)
        )
        far = min(x_limit, z_limit)
        for chain, y, distance in (
            (hole_low, -half_thickness, radius),
            (hole_high, half_thickness, radius),
            (edge_low, -half_thickness, far),
            (edge_high, half_thickness, far),
        ):
            chain.append((center_x + dx * distance, y, LAMP_Z + dz * distance))
    for i in range(len(angles)):
        j = (i + 1) % len(angles)
        mesh.extend(
            (
                ((edge_low[i], edge_low[j], hole_low[j], hole_low[i]), WALL),
                ((edge_high[j], edge_high[i], hole_high[i], hole_high[j]), WALL),
                ((hole_low[i], hole_low[j], hole_high[j], hole_high[i]), WALL),
            )
        )


def spot_profile(mesh: list[Surface], center_x: float) -> None:
    radius = float(AMBER_SPOT_RADIUS_MM) / 1000
    depth = -SCREEN_DEPTH_MM / 1000
    for offset, part, color in (
        (0.0024, 1.0, (223, 163, 62)),
        (0.0025, 0.84, AMBER_TEST),
        (0.0026, 0.60, (255, 240, 160)),
    ):
        disk_xz(mesh, center_x, depth - offset, LAMP_Z, radius * part, color)
