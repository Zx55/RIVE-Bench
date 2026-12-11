"""Physical arcade, marked terraces, centerline paths and stone fountain."""

import math

from .layout import (
    ENTRANCE_X,
    ENTRY_LOW,
    ENTRY_Y,
    EXIT_HIGH,
    FOUNTAIN,
    LANDINGS,
    SHIFT_Y,
    WALKS,
    Color,
    State,
    Vec2,
    Vec3,
    entrance_high,
    landing_of_low,
    path,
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


GROUND = (161, 164, 152)
GRASS = (86, 107, 69)
STONE = (145, 133, 112)
STONE_LITE = (178, 164, 138)
STONE_SHADE = (98, 95, 83)
ROOF = (112, 109, 96)
BRONZE = (69, 78, 72)
RAIL_WOOD = (163, 130, 95)
BRICK = (199, 143, 107)
CENTER = (244, 210, 160)
STRIPE_RED = (184, 76, 59)
STRIPE_IVORY = (232, 224, 188)
PALE = (216, 204, 171)
BLUE_GRAY = (115, 145, 148)
WATER = (77, 130, 143)


def segment(
    mesh: list[Surface],
    a: Vec2,
    b: Vec2,
    width: float,
    bottom: float,
    top: float,
    color: Color,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    factor = width / (2 * math.hypot(dx, dy))
    nx, ny = -dy * factor, dx * factor
    bottom_poly = (
        (a[0] + nx, a[1] + ny, bottom),
        (a[0] - nx, a[1] - ny, bottom),
        (b[0] - nx, b[1] - ny, bottom),
        (b[0] + nx, b[1] + ny, bottom),
    )
    top_poly = tuple((x, y, top) for x, y, _ in bottom_poly)
    mesh.extend(((bottom_poly[::-1], color), (top_poly, color)))
    for i in range(4):
        j = (i + 1) % 4
        mesh.append(((bottom_poly[i], bottom_poly[j], top_poly[j], top_poly[i]), color))


def park_paving(mesh: list[Surface]) -> None:
    box(mesh, (0, -2, -0.13), (23.0, 33, 0.24), GRASS)
    for i in range(-8, 8):
        for j in range(-18, 12):
            shade = ((i * 13 + j * 23) % 9 - 4) * 2
            color = tuple(c + shade for c in GROUND)
            box(
                mesh, (i + 0.5, j + 0.5 + SHIFT_Y, -0.022), (0.979, 0.979, 0.041), color
            )


def mouth(mesh: list[Surface], x: float, y: float, height: float) -> None:
    # The narrow central railing and arch edge repeat at the two faces.
    for sx in (-1.27, 1.27):
        box(mesh, (x + sx, y, (height + 2.22) / 2), (0.43, 0.54, height + 2.22), STONE)
        box(mesh, (x + sx, y, height + 1.98), (0.51, 0.61, 0.075), STONE_LITE)
    box(mesh, (x, y, height + 2.28), (2.96, 0.58, 0.32), STONE)
    box(mesh, (x, y, height + 2.47), (3.09, 0.64, 0.082), STONE_LITE)
    for offset in (-0.99, 0.99):
        box(mesh, (x + offset, y - 0.075, height + 0.21), (0.085, 0.18, 0.42), BRONZE)
    if height > 0.2:
        box(mesh, (x, y, height / 2), (2.14, 0.49, height), STONE_SHADE)


def apron_rails(mesh: list[Surface], x: float, y0: float, y1: float, z: float) -> None:
    for dx in (-0.97, 0.97):
        for y in (y0, y1, (y0 + y1) / 2):
            box(mesh, (x + dx, y, z + 0.46), (0.079, 0.083, 0.94), BRONZE)
        box(
            mesh,
            (x + dx, (y0 + y1) / 2, z + 0.93),
            (0.096, y1 - y0 + 0.08, 0.073),
            RAIL_WOOD,
        )


def striped_tag(mesh: list[Surface], x: float, height: float) -> None:
    x = x - 1.09
    y = ENTRY_Y - 0.34
    box(mesh, (x, y, height + 1.13), (0.56, 0.095, 0.67), STRIPE_IVORY)
    for i in (-1, 0, 1):
        middle = height + 1.13 + i * 0.183
        polygon = (
            (x - 0.273, y - 0.049, middle - 0.095),
            (x + 0.273, y - 0.049, middle + 0.024),
            (x + 0.273, y - 0.049, middle + 0.098),
            (x - 0.273, y - 0.049, middle - 0.021),
        )
        mesh.append((polygon, STRIPE_RED))


def front_flight(mesh: list[Surface]) -> None:
    high_x = ENTRANCE_X[0]
    box(mesh, (high_x, -12.05, EXIT_HIGH / 2), (2.15, 2.85, EXIT_HIGH), STONE)
    apron_rails(mesh, high_x, -13.27, -10.85, EXIT_HIGH)
    for k in range(13):
        height = EXIT_HIGH * (k + 1) / 13
        y = -16.17 + 0.215 * k
        box(mesh, (high_x, y, height / 2), (2.13, 0.224, height), STONE_LITE)


def rear_flight(mesh: list[Surface], x: float) -> None:
    for k in range(14):
        height = EXIT_HIGH * (14 - k) / 14
        y = -3.60 + k * 0.246
        box(mesh, (x, y, height / 2), (1.98, 0.255, height), STONE_LITE)
        box(mesh, (x, y + 0.119, height + 0.004), (1.99, 0.022, 0.016), STONE_SHADE)
        for dx in (-1.05, 1.05):
            if k % 3 == 0:
                box(mesh, (x + dx, y, height + 0.435), (0.070, 0.067, 0.87), BRONZE)
    for dx in (-1.05, 1.05):
        for k in range(14):
            height = EXIT_HIGH * (14 - k) / 14
            segment(
                mesh,
                (x + dx, -3.725 + k * 0.246),
                (x + dx, -3.48 + k * 0.246),
                0.073,
                height + 0.84,
                height + 0.91,
                RAIL_WOOD,
            )
    box(mesh, (x, -0.11, 0.036), (2.08, 0.25, 0.072), STONE_LITE)


def landing_marks(mesh: list[Surface]) -> None:
    for ix, (x, y) in enumerate(LANDINGS):
        color = PALE if ix == 0 else BLUE_GRAY
        box(mesh, (x, y, 0.036), (1.88, 0.82, 0.078), (130, 128, 116))
        for j in range(4):
            delta = (j - 1.5) * 0.203
            if ix == 0:
                box(mesh, (x, y + delta, 0.078), (1.84, 0.19, 0.008), color)
                box(
                    mesh,
                    (x + 0.38, y + delta, 0.084),
                    (0.025, 0.188, 0.006),
                    STONE_LITE,
                )
            else:
                box(
                    mesh,
                    (x - 0.454 + (-1) ** j * 0.079, y + delta, 0.078),
                    (0.75, 0.19, 0.008),
                    color,
                )
                box(
                    mesh,
                    (x + 0.454 + (-1) ** j * 0.079, y + delta, 0.078),
                    (0.75, 0.19, 0.008),
                    color,
                )
        cylinder(mesh, (x, y, 0.084), 0.104, 0.104, 0.012, BRONZE, sides=20)


def arcade_shell(mesh: list[Surface]) -> None:
    for x in (-5.10, 5.10):
        box(mesh, (x, -5.47, 2.43), (0.24, 10.66, 4.86), STONE_SHADE)
    box(mesh, (0, -9.92, 2.42), (1.94, 0.51, 4.84), STONE)
    box(mesh, (0, -4.56, 2.42), (0.48, 0.51, 4.84), STONE)
    for xs in (-1, 1):
        box(mesh, (xs * 3.05, -7.17, 2.43), (4.09, 0.34, 4.86), STONE_SHADE)
    box(mesh, (0, -7.17, 2.36), (2.08, 0.36, 0.24), STONE)
    box(mesh, (0, -7.17, 4.77), (2.08, 0.36, 0.17), STONE)
    for y in (-8.87, -5.62):
        box(mesh, (0, y, 2.45), (0.73, 0.32, 4.90), STONE)
    box(mesh, (0, -5.50, 4.90), (10.83, 11.28, 0.26), ROOF)
    box(mesh, (0, 0.13, 4.79), (10.88, 0.19, 0.26), STONE)
    for x in (-4.68, 0, 4.68):
        box(mesh, (x, -5.52, 5.055), (0.102, 11.30, 0.075), STONE_SHADE)
    box(mesh, (0, ENTRY_Y, 2.50), (0.45, 0.91, 5.00), STONE)
    for ix, x in enumerate(ENTRANCE_X):
        elevation = EXIT_HIGH if ix == 0 else ENTRY_LOW
        mouth(mesh, x, ENTRY_Y, elevation)
        if ix == 0:
            front_flight(mesh)
        else:
            box(mesh, (x, -12.48, 0.067), (2.17, 3.77, 0.134), STONE_LITE)
            apron_rails(mesh, x, -13.77, -10.91, ENTRY_LOW)
    landing_marks(mesh)


def stripe(mesh: list[Surface], state: State) -> None:
    stripe_ix = 0 if entrance_high(state) else 1
    striped_tag(mesh, ENTRANCE_X[stripe_ix], EXIT_HIGH if stripe_ix == 0 else ENTRY_LOW)


def exits(mesh: list[Surface], state: State) -> None:
    low_ix = landing_of_low(state)
    for ix, (x, y) in enumerate(LANDINGS):
        if ix != low_ix:
            mouth(mesh, x, -3.71, EXIT_HIGH)
            rear_flight(mesh, x)
        else:
            mouth(mesh, x, -3.71, ENTRY_LOW)
            box(mesh, (x, -1.83, ENTRY_LOW / 2), (2.15, 3.79, ENTRY_LOW), STONE_LITE)
            apron_rails(mesh, x, -3.35, -0.16, ENTRY_LOW)


def walk_mesh(mesh: list[Surface], state: State) -> None:
    for walk in WALKS:
        points = path(state, walk)
        for a, b in zip(points[:-1], points[1:], strict=True):
            segment(mesh, a, b, 0.48, 0.007, 0.029, BRICK)
            segment(mesh, a, b, 0.042, 0.030, 0.033, CENTER)
        for x, y in points[1:-1]:
            cylinder(mesh, (x, y, 0.007), 0.24, 0.24, 0.0215, BRICK, sides=24)
            cylinder(mesh, (x, y, 0.034), 0.019, 0.019, 0.004, CENTER, sides=14)
        bench_x = walk.turn[0] + (-0.76 if walk.endpoint == 0 else 0.76)
        bench_y = walk.turn[1] + 0.015
        bench(mesh, bench_x, bench_y, walk.color)


def bench(mesh: list[Surface], x: float, y: float, color: Color) -> None:
    box(mesh, (x, y, 0.02), (0.67, 1.60, 0.055), STONE_LITE)
    for dy in (-0.48, 0.48):
        box(mesh, (x, y + dy, 0.19), (0.44, 0.091, 0.36), BRONZE)
        box(mesh, (x - 0.19, y + dy, 0.47), (0.081, 0.081, 0.94), BRONZE)
    for dx in (-0.129, 0, 0.129):
        box(mesh, (x + dx, y, 0.405), (0.107, 1.32, 0.047), color)
    for z in (0.59, 0.75, 0.91):
        box(mesh, (x - 0.194, y, z), (0.049, 1.32, 0.102), color)


def fountain(mesh: list[Surface]) -> None:
    x, y = FOUNTAIN
    cylinder(mesh, (x, y, 0), 1.18, 1.18, 0.065, PALE, sides=48)
    cylinder(mesh, (x, y, 0.065), 0.81, 0.81, 0.20, STONE_LITE, sides=48)
    cylinder(mesh, (x, y, 0.267), 0.67, 0.67, 0.012, WATER, sides=48)
    cylinder(mesh, (x, y, 0.275), 0.218, 0.177, 0.31, STONE, sides=24)
    cylinder(mesh, (x, y, 0.585), 0.146, 0.108, 0.085, BRONZE, sides=24)


def interior_decks(mesh: list[Surface], state: State) -> None:
    low_out = landing_of_low(state)
    for high in (False, True):
        start_x = ENTRANCE_X[0 if high else 1]
        end_x = LANDINGS[low_out ^ int(high)][0]
        height = EXIT_HIGH if high else ENTRY_LOW
        bend_in = math.copysign(0.82, start_x)
        bend_out = math.copysign(1.39, end_x)
        points = (
            (start_x, -10.79),
            (start_x, -9.42),
            (bend_in, -8.10),
            (0, -7.47),
            (0, -6.85),
            (bend_out, -6.04),
            (end_x, -5.22),
            (end_x, -3.65),
        )
        for a, b in zip(points[:-1], points[1:], strict=True):
            segment(mesh, a, b, 1.55, height - 0.115, height, STONE_LITE)
        for x, y in points[1:-1]:
            cylinder(
                mesh, (x, y, height - 0.115), 0.775, 0.775, 0.115, STONE_LITE, sides=20
            )
