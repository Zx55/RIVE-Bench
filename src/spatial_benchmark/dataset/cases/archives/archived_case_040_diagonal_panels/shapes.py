"""Physical end stiles, large opaque canopy, and a marked plaza approach."""

import math

from .layout import (
    ANCHORS,
    POSTS,
    POST_HALF_WIDTH,
    RADIUS,
    Color,
    Mode,
    Panel,
    Vec3,
    XY,
    ends,
    view_sign,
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


PAVERS = (169, 165, 149)
LAWN = (86, 104, 66)
STONE = (135, 135, 125)
STEEL = (77, 90, 88)
ROOF = (122, 131, 129)
DARK_ROOF = (97, 107, 107)
BRASS = (188, 143, 62)
CREAM = (235, 224, 181)
SIGN = (243, 232, 181)
TEAL = (52, 132, 133)
COPPER = (169, 111, 72)
MARK_COLORS = (TEAL, (214, 195, 147), COPPER, (92, 98, 105))


def prism(
    mesh: list[Surface], poly: tuple[XY, ...], bottom: float, top: float, color: Color
) -> None:
    lower = tuple((*p, bottom) for p in poly)
    upper = tuple((*p, top) for p in poly)
    mesh.extend(((lower[::-1], color), (upper, color)))
    for i in range(len(poly)):
        k = (i + 1) % len(poly)
        mesh.append(((lower[i], lower[k], upper[k], upper[i]), color))


def span(
    mesh: list[Surface],
    a: XY,
    b: XY,
    width: float,
    bottom: float,
    top: float,
    color: Color,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = width / (2 * math.hypot(dx, dy))
    sx, sy = -t * dy, t * dx
    points = (
        (a[0] + sx, a[1] + sy),
        (a[0] - sx, a[1] - sy),
        (b[0] - sx, b[1] - sy),
        (b[0] + sx, b[1] + sy),
    )
    prism(mesh, points, bottom, top, color)


def plaza(mesh: list[Surface]) -> None:
    box(mesh, (0, 0, -0.12), (30.5, 26.7, 0.225), LAWN)
    for x in range(-12, 12):
        for y in range(-10, 12):
            delta = ((x * 31 + y * 19) % 7 - 3) * 2
            color = tuple(v + delta for v in PAVERS)
            box(mesh, (x + 0.5, y + 0.5, -0.020), (0.979, 0.979, 0.038), color)
    for x in (-10.6, 10.6):
        box(mesh, (x, -2.26, 0.070), (0.29, 7.25, 0.146), STONE)
    for x in (-8.93, 7.75):
        box(mesh, (x, -8.12, 0.190), (0.74, 0.54, 0.39), (152, 114, 83))
        for y in (-0.18, 0, 0.18):
            cylinder(
                mesh, (x, y - 8.12, 0.35), 0.185, 0.104, 0.31, (91, 110, 64), sides=12
            )


def canopy(mesh: list[Surface]) -> None:
    box(mesh, (0, 0, 3.45), (15.93, 13.75, 0.16), ROOF)
    box(mesh, (0, 0, 3.34), (15.85, 13.68, 0.115), DARK_ROOF)
    for x, y in POSTS:
        box(mesh, (x, y, 0.11), (0.43, 0.43, 0.22), STONE)
        box(mesh, (x, y, 1.74), (2 * POST_HALF_WIDTH, 2 * POST_HALF_WIDTH, 3.25), STEEL)
    for z in (1.04, 3.04):
        box(mesh, (-7.65, -6.69, z), (0.198, 0.198, 0.103), CREAM)
    for x in (-6.65, -4.0, -1.33, 1.33, 4.0, 6.65):
        box(mesh, (x, 0, 3.56), (0.051, 13.72, 0.057), DARK_ROOF)
    for y in (-6.82, 6.82):
        box(mesh, (0, y, 3.52), (16.0, 0.093, 0.092), STEEL)


def anchors(mesh: list[Surface]) -> None:
    for index, ((x, y), color) in enumerate(zip(ANCHORS, MARK_COLORS, strict=True)):
        box(mesh, (x, y, 0.194), (0.541, 0.535, 0.386), STONE)
        box(mesh, (x, y, 0.485), (0.54, 0.53, 0.190), color)
        if index in (0, 1):
            offsets = (-0.12, 0.12) if index == 0 else (0.04,)
            stripe = CREAM if index == 0 else STEEL
            for n in offsets:
                box(mesh, (x + n, y, 0.583), (0.057, 0.524, 0.009), stripe)
                box(mesh, (x + n, y - 0.268, 0.485), (0.056, 0.008, 0.182), stripe)
                box(mesh, (x - 0.273, y + n, 0.485), (0.008, 0.057, 0.182), stripe)
        if index == 2:
            for n in (-0.11, 0.11):
                cylinder(mesh, (x, y + n, 0.582), 0.042, 0.038, 0.015, STEEL, sides=18)
                box(mesh, (x - 0.272, y + n, 0.484), (0.009, 0.083, 0.074), STEEL)
        if index == 3:
            cylinder(mesh, (x, y, 0.581), 0.065, 0.06, 0.016, CREAM, sides=18)


def end_stile(mesh: list[Surface], center: XY, face: Color, cap: Color) -> None:
    x, y = center
    height = 0.231 if cap == BRASS else 0.166
    angles = [n * math.tau / 48 for n in range(48)]
    rings = [
        tuple((x + radius * math.cos(a), y + radius * math.sin(a), z) for a in angles)
        for z, radius in (
            (0.203, RADIUS),
            (2.405, RADIUS),
            (2.405 + height, RADIUS),
            (2.441 + height, 0.047),
        )
    ]
    mesh.extend(((rings[0][::-1], face), (rings[-1], cap)))
    for lower, upper, color in zip(
        rings[:-1], rings[1:], (face, cap, cap), strict=True
    ):
        for index in range(48):
            next_index = (index + 1) % 48
            mesh.append(
                (
                    (lower[index], lower[next_index], upper[next_index], upper[index]),
                    color,
                )
            )


def sculpture(mesh: list[Surface], panel: Panel) -> None:
    a, b = ends(panel)
    span(mesh, a, b, 0.076, 0.318, 2.397, panel.color)
    for point, contrast in ((a, BRASS), (b, CREAM)):
        x, y = point
        cylinder(mesh, (x, y, -0.001), 0.178, 0.157, 0.222, STEEL, sides=32)
        end_stile(mesh, point, panel.color, contrast)
    dx, dy = panel.span
    for ratio in (0.26, 0.74):
        x = a[0] + dx * ratio
        y = a[1] + dy * ratio
        span(
            mesh,
            (x, y),
            (x + dx * 0.033, y + dy * 0.033),
            0.083,
            1.286,
            1.431,
            panel.color,
        )


def view_marker(mesh: list[Surface], mode: Mode) -> None:
    sign = view_sign(mode)
    x, y = sign * 10.10, 10.10
    cylinder(mesh, (x, y, 0.003), 0.279, 0.279, 0.006, SIGN, sides=40)
    cylinder(mesh, (x, y, 0.010), 0.171, 0.171, 0.004, STEEL, sides=40)
    p = (sign * 9.93, 9.93)
    end = (sign * 8.06, 8.06)
    span(mesh, p, (sign * 8.32, 8.32), 0.174, 0.003, 0.012, SIGN)
    neck = (sign * 8.49, 8.49)
    normal = (-sign / math.sqrt(2), 1 / math.sqrt(2))
    prism(
        mesh,
        (
            end,
            (neck[0] + 0.251 * normal[0], neck[1] + 0.251 * normal[1]),
            (neck[0] - 0.251 * normal[0], neck[1] - 0.251 * normal[1]),
        ),
        0.004,
        0.014,
        SIGN,
    )
