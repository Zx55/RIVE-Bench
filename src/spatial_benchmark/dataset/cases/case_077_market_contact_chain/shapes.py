"""Paving, tray plates and the two rear ledger assemblies."""

import math

from .layout import (
    LEDGER_BOTTOM,
    LEDGER_TOP,
    RUNNER_BOTTOM,
    RUNNER_TOP,
    RUNNERS,
    Color,
    State,
    foot_gap,
    pads,
)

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


GROUND = (173, 160, 137)
WOOD = (127, 96, 60)
TIMBER = (151, 112, 76)
CANVAS = (202, 190, 152)
CANVAS_DARK = (146, 132, 104)
RED = (169, 55, 50)
DARK = (68, 80, 78)
PALE = (160, 159, 140)
CAPS = ((89, 96, 99), (194, 196, 182), (163, 114, 64), (111, 79, 61))


def paving(m: list[Surface]) -> None:
    box(m, (0, 1, -0.064), (43, 39, 0.128), GROUND)
    for y in (-5, -3, -1, 1, 3, 5):
        box(m, (0, y, 0.004), (30, 0.027, 0.012), (144, 138, 122))
    for x in (-6, -4, -2, 0, 2, 4, 6):
        box(m, (x, 0, 0.006), (0.027, 25, 0.010), (143, 133, 117))


def shelter(m: list[Surface]) -> None:
    for x in (-3.47, 3.47):
        for y in (-1.39, 1.55):
            box(m, (x, y, 1.43), (0.073, 0.079, 2.86), DARK)
    box(m, (0, 0.06, 2.92), (7.20, 3.04, 0.106), (126, 137, 119))
    for x in (-2.8, -1.4, 0, 1.4, 2.8):
        box(m, (x, 0.05, 2.99), (0.12, 3.11, 0.06), (148, 154, 133))
    box(m, (0, -1.09, 0.715), (6.30, 0.071, 0.813), CANVAS)
    for x in range(-3, 4):
        box(m, (x * 0.82, -1.133, 0.712), (0.124, 0.055, 0.779), (190, 171, 126))
    box(m, (0, 1.23, 1.56), (6.35, 0.066, 0.58), CANVAS_DARK)
    for x in (-3.10, -2.04, -1.02, 0, 1.02, 2.04, 3.10):
        box(m, (x, 1.268, 1.56), (0.071, 0.040, 0.56), CANVAS)
    box(m, (0, 1.274, 1.290), (6.39, 0.053, 0.045), CANVAS)


def tray(m: list[Surface], x: float, hue: Color) -> None:
    box(m, (x, -0.16, 1.342), (1.343, 1.57, 0.064), hue)
    for side in (-1, 1):
        box(m, (x + side * 0.642, -0.16, 1.405), (0.06, 1.56, 0.103), hue)
        box(m, (x, -0.16 + side * 0.759, 1.405), (1.34, 0.058, 0.104), hue)


def fixed_frame(m: list[Surface]) -> None:
    for index, (x, cap) in enumerate(zip(RUNNERS, CAPS, strict=True)):
        box(m, (x, -0.025, (RUNNER_BOTTOM + RUNNER_TOP) / 2), (0.266, 2.46, 0.17), WOOD)
        for y in (-1.255, 1.207):
            box(m, (x, y, 1.229), (0.265, 0.048, 0.147), cap)
        box(m, (x, 1.16, 1.235), (0.287, 0.073, 0.204), WOOD)
        marks = (
            ((-0.056, 0.00), (0.056, 0.00)),
            ((-0.068, -0.010), (0, 0.018), (0.068, -0.010)),
            ((0, 0.00),),
            ((-0.052, -0.017), (0.052, 0.017)),
        )[index]
        fastener = (228, 172, 96) if index in (0, 3) else (84, 77, 65)
        for front_or_back in (-1.284, 1.235):
            for dx, dz in marks:
                box(
                    m,
                    (x + dx, front_or_back, 1.218 + dz),
                    (0.037, 0.009, 0.034),
                    fastener,
                )
    box(m, (0, -0.59, 1.04), (6.30, 0.26, 0.20), RED)
    for x in (-2.49, 2.49):
        box(m, (x, -0.59, 0.464), (0.18, 0.225, 0.932), RED)
        box(m, (x, -0.59, 0.046), (0.33, 0.32, 0.092), RED)
    for x, color in ((-1.58, DARK), (1.58, PALE)):
        box(
            m,
            (x, 0.68, (LEDGER_BOTTOM + LEDGER_TOP) / 2),
            (3.071, 0.292, LEDGER_TOP - LEDGER_BOTTOM),
            color,
        )
    support_x = 3.1655
    box(m, (support_x, 0.68, 1.38), (0.100, 0.155, 2.76), (112, 110, 98))
    box(m, (3.105, 0.83, 0.807), (0.194, 0.045, 0.079), (102, 101, 91))
    for x_fastener in (3.062, 3.154):
        box(m, (x_fastener, 0.857, 0.807), (0.032, 0.019, 0.031), (194, 184, 154))


def deck_pads(m: list[Surface], state: State) -> None:
    for patch in pads(state):
        x = RUNNERS[patch.runner]
        h = patch.pad_top - LEDGER_TOP
        box(
            m,
            (x, 0.68, LEDGER_TOP + h / 2),
            (0.235, 0.274, h),
            DARK if patch.ledger == 0 else PALE,
        )


def legs(m: list[Surface], state: State) -> None:
    for j, (x, color) in enumerate(((-1.58, DARK), (1.58, PALE))):
        gap = foot_gap(state, j)
        box(
            m,
            (x, 0.68, (LEDGER_BOTTOM + gap) / 2),
            (0.224, 0.261, LEDGER_BOTTOM - gap),
            color,
        )
        box(m, (x, 0.68, gap + 0.052), (0.31, 0.29, 0.104), color)


def scenery(m: list[Surface]) -> None:
    for x, y in ((-4.03, 0.65), (4.11, 0.55)):
        box(m, (x, y, 0.18), (0.67, 0.58, 0.36), TIMBER)
        for yy in (y - 0.281, y + 0.281):
            for z in (0.08, 0.17, 0.26):
                box(m, (x, yy, z), (0.67, 0.039, 0.027), WOOD)
        cylinder(m, (x, y, 0.37), 0.188, 0.23, 0.15, (99, 121, 77))
    for x, y in ((-4.9, -1.4), (4.8, 1.1)):
        cylinder(m, (x, y, 0), 0.23, 0.28, 0.42, (142, 94, 74))
        cylinder(m, (x, y, 0.37), 0.16, 0.33, 0.47, (92, 120, 71))
