"""Street masonry, glazed frame, post bands, sign boards, and the basket."""

import math

from .layout import DATUM, Color, Sign, State, Vec3, post, tip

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


STONE = (172, 159, 137)
PLASTER = (177, 165, 150)
GLAZING = (139, 165, 169)
IRON = (58, 69, 71)
OLIVE = (99, 122, 94)
SLATE = (67, 100, 126)
RED = (205, 41, 42)
CLOTH = (180, 144, 110)
WOOD = (121, 96, 66)
GROUND = (167, 160, 139)
RIM = (200, 188, 159)


def horizontal_strip(
    mesh: list[Surface], left: float, right: float, y: float, z: float, color: Color
) -> None:
    box(mesh, ((left + right) / 2, y, z), (right - left, 0.06, 0.076), color)


def streetside(mesh: list[Surface]) -> None:
    box(mesh, (3, -13, -0.022), (66, 25.98, 0.044), GROUND)
    for x in range(-12, 17, 2):
        box(mesh, (x, -9.15, 0.002), (0.025, 18.22, 0.004), (142, 142, 128))
    for row in (-1.2, -2.7, -4.1, -5.7, -7.3, -10):
        box(mesh, (3, row, 0.004), (38, 0.042, 0.004), (150, 147, 129))
    box(mesh, (0, 0.025, 0.82), (4.36, 0.25, 1.64), STONE)
    box(mesh, (0, 0.025, 4.67), (4.36, 0.25, 2.18), GLAZING)
    for side in (-1, 1):
        box(mesh, (side * 2.05, -0.035, 2.7), (0.27, 0.24, 5.4), STONE)
    for height in (1.62, 3.58):
        box(mesh, (0, -0.109, height), (4.16, 0.08, 0.084), (77, 89, 89))
    for x in (-2.02, 2.02):
        box(mesh, (x, -0.11, 2.58), (0.083, 0.095, 2.02), IRON)
    box(mesh, (-5.61, 0.03, 2.7), (6.90, 0.26, 5.4), PLASTER)
    box(mesh, (8.39, 0.04, 2.9), (12.73, 0.26, 5.8), PLASTER)
    box(mesh, (3.12, -1.34, 2.69), (0.26, 2.98, 5.38), STONE)
    for z, color in DATUM:
        horizontal_strip(mesh, 3.8, 13.3, -0.13, z, color)
    for x in (4.48, 6.52, 8.62, 10.73, 12.8):
        box(mesh, (x, -0.13, 2.1), (0.062, 0.08, 4.18), STONE)
    box(mesh, (0, -3.6, 3.21), (4.14, 0.16, 0.88), CLOTH)
    box(mesh, (0, -3.6, 3.69), (4.18, 0.18, 0.09), WOOD)
    for x in (-2.02, 2.02):
        box(mesh, (x, -3.6, 1.85), (0.094, 0.12, 3.58), (104, 84, 69))


def support(mesh: list[Surface], p: Vec3, color: Color) -> None:
    x, y, _ = p
    box(mesh, (x, y, 2.73), (0.29, 0.27, 5.46), color)
    box(mesh, (x, y, 0.11), (0.53, 0.52, 0.22), STONE)
    for z, band in DATUM:
        box(mesh, (x, y, z), (0.50, 0.30, 0.097), band)
    box(mesh, (x, y, 0.72), (0.34, 0.34, 0.104), (150, 153, 139))


def tether(mesh: list[Surface], state: State) -> None:
    x, y, _ = post(state)
    box(mesh, (x - 0.148, y - 0.088, 0.69), (0.022, 0.038, 0.79), RED)
    box(mesh, (x - 0.149, y - 0.089, 0.39), (0.049, 0.152, 0.15), (169, 156, 116))


def pennant(mesh: list[Surface], state: State) -> None:
    x, y, z = tip(state)
    scale = (
        (6.4 - y) / 11.4 if state in ("primary", "near-post", "blue-sign-up") else 1.0
    )
    half = 0.28 * scale
    height = 0.62 * scale
    frame = (
        (x, y, z),
        (x + half, y, z + height),
        (x - half, y, z + height),
    )
    mesh.append((frame, RED))
    line_x, _, _ = post(state)
    box(
        mesh,
        ((x + line_x) / 2, y, z + height + 0.032),
        (abs(line_x), 0.032, 0.037),
        IRON,
    )


GLYPHS = {
    "B": (
        (
            (0, 0),
            (0, 1),
            (0.65, 1),
            (0.78, 0.86),
            (0.78, 0.66),
            (0.61, 0.51),
            (0, 0.51),
        ),
        ((0.61, 0.51), (0.80, 0.36), (0.80, 0.16), (0.64, 0), (0, 0)),
    ),
    "I": (((0.36, 0), (0.36, 1)), ((0.06, 0), (0.68, 0)), ((0.06, 1), (0.68, 1))),
    "K": (((0, 0), (0, 1)), ((0, 0.45), (0.72, 1)), ((0, 0.45), (0.76, 0))),
    "E": (((0.78, 1), (0, 1), (0, 0), (0.78, 0)), ((0, 0.52), (0.63, 0.52))),
}


def stroke(
    mesh: list[Surface],
    a: tuple[float, float],
    b: tuple[float, float],
    y: float,
    color: Color,
) -> None:
    dx, dz = b[0] - a[0], b[1] - a[1]
    w = 0.011 / math.hypot(dx, dz)
    x, z = dz * w, -dx * w
    mesh.append(
        (
            (
                (a[0] - x, y, a[1] - z),
                (a[0] + x, y, a[1] + z),
                (b[0] + x, y, b[1] + z),
                (b[0] - x, y, b[1] - z),
            ),
            color,
        )
    )


def bike_plaque(mesh: list[Surface]) -> None:
    x, y, z = 2.89, -6.1, 2.78
    box(mesh, (x, y, z), (1.43, 0.068, 0.46), (68, 106, 107))
    for i, word in enumerate("BIKE"):
        for path in GLYPHS[word]:
            coords = tuple(
                (x + 0.57 - (i + a) * 0.31, z - 0.12 + b * 0.27) for a, b in path
            )
            for lo, hi in zip(coords, coords[1:]):
                stroke(mesh, lo, hi, y + 0.04, RIM)


def planter(mesh: list[Surface], x: float, y: float) -> None:
    cylinder(mesh, (x, y, 0), 0.33, 0.40, 0.38, (143, 100, 77))
    cylinder(mesh, (x + 0.12, y, 0.35), 0.25, 0.23, 0.40, OLIVE, 10)
    cylinder(mesh, (x - 0.14, y, 0.35), 0.22, 0.20, 0.52, OLIVE, 10)


def sign(mesh: list[Surface], shape: Sign) -> None:
    x, z, top = shape.x, shape.pavement, shape.bottom
    box(mesh, (x, -0.93, z / 2), (1.92, 1.74, max(0.05, z)), STONE)
    for delta in (-0.63, 0.63):
        box(
            mesh,
            (x + delta, -0.66, (z + top + 0.46) / 2),
            (0.13, 0.12, top + 0.46 - z),
            IRON,
        )
    box(mesh, (x, -0.72, top + 0.25), (1.54, 0.13, 0.50), shape.color)
    for bar in range(3):
        height = top + 0.13 + 0.095 * bar
        box(
            mesh, (x, -0.793, height), (0.60 - 0.10 * bar, 0.02, 0.023), (203, 196, 172)
        )


def basket(mesh: list[Surface]) -> None:
    x, y = -4.15, -1.45
    box(mesh, (x, y, 0.55), (0.64, 0.40, 0.07), WOOD)
    for side in (-1, 1):
        box(mesh, (x + side * 0.28, y, 0.72), (0.058, 0.39, 0.32), WOOD)
        box(mesh, (x, y + side * 0.19, 0.72), (0.61, 0.043, 0.32), (121, 91, 66))
    for z in (0.62, 0.70, 0.78, 0.86):
        box(mesh, (x, y - 0.217, z), (0.65, 0.036, 0.024), (158, 127, 86))
    box(mesh, (x + 0.14, y - 0.234, 0.765), (0.101, 0.05, 0.24), RED)
    box(mesh, (x + 0.14, y - 0.194, 0.90), (0.109, 0.125, 0.049), RED)
    box(mesh, (x, y + 0.27, 0.42), (0.081, 0.10, 0.79), IRON)
    for dx in (-0.30, 0.30):
        cylinder(mesh, (x + dx, y + 0.33, 0.03), 0.11, 0.115, 0.50, IRON, 10)
