"""Weather shelter, boat, pier, and ramp geometry."""

import math

from .layout import (
    COVER_END_Y,
    EXPOSED_END_Y,
    STATIONS,
    WALL_TOP,
    Canoe,
    Color,
    Station,
    Vec3,
    interpolate,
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
    for index in range(sides):
        next_index = (index + 1) % sides
        mesh.append(
            ((lower[index], lower[next_index], upper[next_index], upper[index]), color)
        )


WATER = (88, 135, 150)
WOOD = (137, 102, 73)
DARK = (101, 76, 58)
SLAT = (151, 118, 80)
ROOF = (87, 101, 103)
STONE = (149, 145, 128)
EARTH = (173, 161, 134)
IRON = (56, 63, 65)
RING = (197, 154, 63)
PLANT = (100, 128, 70)


def beam(mesh: list[Surface], a: Vec3, b: Vec3, width: float, color: Color) -> None:
    ax, ay, az = a
    bx, by, bz = b
    d = math.hypot(bx - ax, by - ay)
    side_x = (by - ay) * width / (2 * d) if d else width / 2
    side_y = -(bx - ax) * width / (2 * d) if d else 0
    v = (
        (ax - side_x, ay - side_y, az - 0.04),
        (ax + side_x, ay + side_y, az - 0.04),
        (bx + side_x, by + side_y, bz - 0.04),
        (bx - side_x, by - side_y, bz - 0.04),
        (ax - side_x, ay - side_y, az + 0.04),
        (ax + side_x, ay + side_y, az + 0.04),
        (bx + side_x, by + side_y, bz + 0.04),
        (bx - side_x, by - side_y, bz + 0.04),
    )
    for ids in (
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ):
        mesh.append((tuple(v[i] for i in ids), color))


def ramp(mesh: list[Surface], station: Station, start_y: float, end_y: float) -> None:
    a = interpolate(station.end, start_y)
    b = interpolate(station.end, end_y)
    beam(mesh, a, b, 1.02, SLAT)
    for side in (-1, 1):
        beam(
            mesh,
            (a[0] + side * 0.50, a[1], a[2] + 0.07),
            (b[0] + side * 0.50, b[1], b[2] + 0.07),
            0.12,
            WOOD,
        )
    num = int((end_y - start_y) / 0.22)
    for i in range(1, num):
        row = start_y + i * (end_y - start_y) / num
        backward = interpolate(station.end, row - 0.012)
        forward = interpolate(station.end, row + 0.012)
        seam = tuple(
            (point[0] + sign * 0.445, point[1], point[2] + 0.077)
            for point, sign in (
                (backward, -1),
                (backward, 1),
                (forward, 1),
                (forward, -1),
            )
        )
        mesh.append((seam, DARK))


def sight_ring(mesh: list[Surface], station: Station) -> None:
    x, y, z = station.eye
    cylinder(mesh, (x, y, z - 1.40), 0.15, 0.135, 0.072, RING)
    box(mesh, (x, y, z - 0.73), (0.095, 0.095, 1.34), IRON)
    for n in range(20):
        theta, phi = n * math.tau / 20, (n + 1) * math.tau / 20
        patch = tuple(
            (x + r * math.cos(a), y, z + r * math.sin(a))
            for a, r in ((theta, 0.13), (theta, 0.175), (phi, 0.175), (phi, 0.13))
        )
        mesh.append((patch, RING))
        top_strip = (
            (patch[1][0], y - 0.035, patch[1][2]),
            (patch[2][0], y - 0.035, patch[2][2]),
            (patch[2][0], y + 0.035, patch[2][2]),
            (patch[1][0], y + 0.035, patch[1][2]),
        )
        mesh.append((top_strip, RING))


def landing(mesh: list[Surface], station: Station) -> None:
    x, y, z = station.end
    box(mesh, (x, y + 0.77, z - 0.051), (2.52, 1.79, 0.12), SLAT)
    for n in range(8):
        x_board = x - 1.10 + n * 0.31
        box(
            mesh,
            (x_board, y + 0.77, z + 0.018),
            (0.29, 1.79, 0.022),
            WOOD if n % 3 == 0 else SLAT,
        )
    for side in (-1, 1):
        bx = x + side * 1.14
        for y_post in (y + 0.36, y + 1.46):
            box(mesh, (bx, y_post, z / 2 - 0.12), (0.137, 0.137, z + 0.23), DARK)
    open_left, open_right = station.gap
    for lo, hi in ((x - 1.45, open_left), (open_right, x + 1.45)):
        box(
            mesh,
            ((lo + hi) / 2, station.screen_y, z + WALL_TOP / 2),
            (hi - lo, 0.12, WALL_TOP),
            WOOD,
        )
        if hi - lo > 0.22:
            n = max(2, int((hi - lo) / 0.12))
            for idx in range(n):
                p = lo + (idx + 0.5) * (hi - lo) / n
                box(
                    mesh,
                    (p, station.screen_y - 0.065, z + WALL_TOP / 2),
                    ((hi - lo) / n - 0.022, 0.028, WALL_TOP),
                    SLAT,
                )
    for edge in (open_left - 0.031, open_right + 0.031):
        box(
            mesh,
            (edge, station.screen_y, z + WALL_TOP / 2),
            (0.062, 0.164, WALL_TOP + 0.03),
            DARK,
        )
    for side in (-1, 1):
        side_x = x + side * 1.18
        for side_y in (y + 0.12, y + 1.12):
            box(mesh, (side_x, side_y, z + 0.36), (0.10, 0.10, 0.72), DARK)
        box(mesh, (side_x, y + 0.64, z + 0.71), (0.09, 1.17, 0.12), SLAT)
    sight_ring(mesh, station)


def canoe(mesh: list[Surface], boat: Canoe) -> None:
    x0, x1 = boat.x
    x, y = (x0 + x1) / 2, boat.y
    half = (x1 - x0) / 2
    color = boat.color
    hull = tuple(
        (
            x + half * math.cos(i * math.tau / 32),
            y
            + 0.43
            * math.sin(i * math.tau / 32)
            * abs(math.sin(i * math.tau / 32)) ** 0.43,
            0.2 + 0.03 * abs(math.cos(i * math.tau / 32)),
        )
        for i in range(32)
    )
    lower = tuple(
        (x + 0.84 * (px - x), y + 0.62 * (py - y), 0.005) for px, py, _ in hull
    )
    inner = tuple(
        (x + 0.83 * (px - x), y + 0.74 * (py - y), 0.177) for px, py, _ in hull
    )
    for n in range(len(hull)):
        plus = (n + 1) % len(hull)
        mesh.append(((hull[n], lower[n], lower[plus], hull[plus]), color))
        mesh.append(((hull[n], hull[plus], inner[plus], inner[n]), color))
    mesh.append((inner, tuple(int(c * 0.57) for c in color)))
    for shift in (-0.45, 0.45):
        box(mesh, (x + shift, y, 0.20), (0.23, 0.64, 0.051), WOOD)


def pavilion(mesh: list[Surface]) -> None:
    shell_x0, shell_x1 = -5.5, 5.5
    center_y = (EXPOSED_END_Y + COVER_END_Y) / 2
    length = COVER_END_Y - EXPOSED_END_Y
    box(mesh, (0, center_y, 4.78), (12.0, length + 0.28, 0.22), ROOF)
    for x in (-5.45, -4.15, -2.8, -1.4, 0, 1.4, 2.8, 4.15, 5.45):
        strip = (124, 148, 157) if x == -1.4 else (76, 90, 92)
        width = 0.16 if x == -1.4 else 0.052
        box(mesh, (x, center_y, 4.90), (width, length + 0.30, 0.065), strip)
    vent = (-1.40, 2.62)
    box(mesh, (*vent, 4.951), (0.82, 0.94, 0.083), (158, 92, 52))
    box(mesh, (*vent, 5.017), (0.76, 0.85, 0.11), (147, 79, 44))
    cylinder(mesh, (*vent, 5.065), 0.29, 0.28, 0.076, (211, 191, 149), 24)
    cylinder(mesh, (*vent, 5.129), 0.185, 0.174, 0.115, (62, 64, 64), 24)
    cylinder(mesh, (*vent, 5.222), 0.204, 0.196, 0.042, (78, 77, 72), 24)
    for x in (shell_x0, shell_x1):
        box(mesh, (x, center_y, 2.4), (0.22, length, 4.55), DARK)
        for y in (-3.8, -1.8, 0.2, 2.65):
            box(mesh, (x + 0.17, y, 2.4), (0.22, 0.20, 4.75), WOOD)
    box(mesh, (0, EXPOSED_END_Y + 0.025, 4.16), (11.1, 0.15, 1.08), WOOD)
    for x in (-3.65, 3.65):
        box(mesh, (x, EXPOSED_END_Y + 0.025, 1.82), (3.70, 0.15, 3.59), WOOD)
    box(mesh, (0, COVER_END_Y, 2.38), (10.9, 0.11, 4.73), DARK)
    for j in range(15):
        x = -5.42 + j * 0.75
        box(mesh, (x, COVER_END_Y + 0.062, 2.38), (0.68, 0.04, 4.61), SLAT)
    for station in STATIONS:
        x, _, deck = interpolate(station.end, COVER_END_Y)
        box(mesh, (x, COVER_END_Y + 0.09, deck + 0.90), (1.02, 0.062, 1.80), WOOD)
        for side in (-1, 1):
            box(
                mesh,
                (x + side * 0.56, COVER_END_Y + 0.12, deck + 0.96),
                (0.092, 0.12, 1.97),
                DARK,
            )
        box(mesh, (x, COVER_END_Y + 0.12, deck + 1.96), (1.21, 0.12, 0.11), DARK)
        box(
            mesh,
            (x + 0.36, COVER_END_Y + 0.15, deck + 0.86),
            (0.12, 0.054, 0.041),
            IRON,
        )


def terrain() -> list[Surface]:
    mesh: list[Surface] = []
    box(mesh, (0, 15, -4.0), (150, 65, 8.0), WATER)
    box(mesh, (0, -14, 0.26), (35, 21.7, 0.50), EARTH)
    box(mesh, (0, -14, 0.45), (17.0, 20.0, 0.02), STONE)
    for box_x in (-2.0, 2.0):
        box(mesh, (box_x, -6.15, 0.625), (0.15, 4.60, 0.28), STONE)
    for y in (-8.3, -7.7, -7.1, -6.5, -5.9, -5.3, -4.7, -4.1):
        box(mesh, (0, y, 0.515), (3.88, 0.021, 0.007), (135, 131, 117))
    for y in (-8.30, -4.05):
        box(mesh, (0, y, 0.60), (3.99, 0.09, 0.16), STONE)
    return mesh


def structure() -> list[Surface]:
    mesh: list[Surface] = []
    pavilion(mesh)
    for station in STATIONS:
        ramp(mesh, station, COVER_END_Y, station.end[1])
        landing(mesh, station)
    return mesh
