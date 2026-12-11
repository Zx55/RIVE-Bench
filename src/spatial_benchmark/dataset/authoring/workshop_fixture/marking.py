"""Indexed faces, machined openings, relay lines and durable position marks."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Color,
    Plate,
    Point2,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis

RED: Color = (222, 74, 44)
BLUE: Color = (35, 134, 205)
TEAL: Color = (55, 206, 151)
VIOLET: Color = (163, 86, 202)
AMBER: Color = (229, 176, 50)
IRON: Color = (106, 123, 125)
ALLOY: Color = (155, 165, 164)
BLACK: Color = (49, 55, 58)
WOOD: Color = (160, 120, 79)
COLORS = (BLUE, AMBER, TEAL, VIOLET)


def tag(
    plate: Plate, xy: Point2, words: str, *, size: float = 0.35, z: float | None = None
) -> None:
    """Stencil a short physical part marking on the fixture."""
    plate.label(xy, words, size=size, z=z)


def grid(
    plate: Plate,
    name: str,
    origin: Point2,
    nx: int,
    ny: int,
    pitch: float,
    *,
    back: Color = ALLOY,
    left: int = 0,
) -> tuple[Axis, Axis]:
    """Create an orthogonal perforation grid with physical registration marks."""
    ox, oy = origin
    plate.rect(
        (ox + (nx - left) * pitch / 2, oy + ny * pitch / 2),
        ((nx + left) * pitch + 0.55, ny * pitch + 0.55),
        back,
        depth=0.20,
        z=0.16,
    )
    for i in range(-left, nx + 1):
        for j in range(ny + 1):
            plate.disk((ox + i * pitch, oy + j * pitch), 0.037, BLACK, z=0.274)
    horiz = Axis(name + "x", "x", ox, oy - 0.46, pitch, nx)
    vert = Axis(name + "y", "y", oy, ox - 0.46, pitch, ny)
    horiz.draw(plate)
    vert.draw(plate)
    return horiz, vert


def mark(
    plate: Plate,
    key: str,
    axes: tuple[Axis, Axis],
    position: tuple[int, int],
    color: Color,
    *,
    keys: tuple[str, str] | None = None,
    radius: float = 0.13,
) -> None:
    """Put a real indexed stud on a two-dimensional machine face."""
    x, y = position
    hx, vy = axes
    point = hx.point(x, vy.start + y * vy.pitch)
    plate.stud(key, point, color, radius=radius, z=0.455)
    if keys is not None:
        hx.read(plate, keys[0], x, point[1], color, marker=key)
        vy.read(plate, keys[1], y, point[0], color, marker=key)


def arrow(
    plate: Plate,
    a: Point2,
    b: Point2,
    color: Color,
    *,
    width: float = 0.075,
    z: float = 0.295,
) -> None:
    """Paint an arrow on a member or indicate the direction of a travel guide."""
    x, y = b[0] - a[0], b[1] - a[1]
    span = (x * x + y * y) ** 0.5
    ux, uy = x / span, y / span
    plate.strip(a, b, color, width=width, z=z)
    for side in (-1, 1):
        edge = (
            b[0] - 0.32 * ux - side * 0.22 * uy,
            b[1] - 0.32 * uy + side * 0.22 * ux,
        )
        plate.strip(edge, b, color, width=width, z=z)


def rail(
    plate: Plate,
    key: str,
    y: float,
    readings: tuple[tuple[str, int, Color], ...],
    *,
    label: str,
    start: float = -5.7,
    pitch: float = 0.86,
    count: int = 10,
    left: int = 0,
) -> None:
    """Build one track and observe each stop along its common indexed axis."""
    plate.rect(
        (start + (count - left) * pitch / 2, y),
        ((count + left) * pitch + 0.70, 0.94),
        IRON,
        depth=0.20,
        z=0.17,
    )
    plate.strip(
        (start - left * pitch, y + 0.06),
        (start + count * pitch, y + 0.06),
        CREAM,
        width=0.032,
        z=0.283,
    )
    axis = Axis(key, "x", start, y - 0.30, pitch, count)
    axis.draw(plate, z=0.33)
    for slot, (field, value, color) in enumerate(readings):
        at = y + 0.11 + slot * 0.22
        loc = axis.point(value, at)
        plate.disk(loc, 0.16, BLACK, z=0.305)
        axis.read(plate, field, value, at, color, z=0.354, radius=0.103)
    if label:
        tag(plate, (start - left * pitch - 0.7, y), label, size=0.33)


def gear(
    plate: Plate,
    center: Point2,
    count: int,
    radius: float,
    *,
    color: Color = IRON,
    keyed: bool = False,
) -> None:
    """Model visible machined teeth and the shaft bore in plan."""
    plate.disk(center, radius, color, z=0.25)
    for tooth in range(count):
        angle = tooth * 2 * pi / count
        ux, uy = cos(angle), sin(angle)
        plate.strip(
            (center[0] + 0.87 * radius * ux, center[1] + 0.87 * radius * uy),
            (center[0] + 1.10 * radius * ux, center[1] + 1.10 * radius * uy),
            color,
            width=0.18,
            z=0.26,
        )
    plate.disk(center, 0.24, BLACK, z=0.29)
    if keyed:
        plate.rect((center[0] + 0.23, center[1]), (0.25, 0.13), BRASS, z=0.31)


def offcut(
    title: str,
    kind: str,
    *,
    color: Color = BLUE,
) -> Plate:
    """Build a similarly finished but visibly incompatible adjacent component."""
    plate = Plate(title, width=12, height=7)
    plate.rect((0, 0), (9.0, 5.0), WOOD, depth=0.33, z=0.15)
    plate.rect((-0.55, -0.25), (6.40, 1.85), IRON, depth=0.30, z=0.41)
    for x in (-2.9, 1.75):
        plate.disk((x, -0.25), 0.48, BLACK, z=0.61)
        plate.disk((x, -0.25), 0.28, ALLOY, z=0.67)
    if kind == "collar":
        axes = grid(plate, "lathe", (-3.2, -2.05), 6, 4, 0.90, back=IRON)
        for i, finish in enumerate((RED, TEAL)):
            x, y = axes[0].point(1 + 3 * i)[0], 0.20
            plate.disk((x, y), 0.74, finish, z=0.37)
            plate.disk((x, y), 0.47, BLACK, z=0.40)
            plate.rect((x + 0.16, y + 0.37), (0.21, 0.30), ALLOY, depth=0.15, z=0.46)
    elif kind == "rope":
        plate.rect((0, 1.70), (7.0, 0.66), IRON, depth=0.42, z=0.31)
        plate.rect((-1.7, 0.9), (0.28, 1.73), BLACK, depth=0.30, z=0.32)
        plate.rect((1.7, 0.9), (0.28, 1.73), BLACK, depth=0.30, z=0.32)
        for x in (-1.7, 1.7):
            plate.disk((x, -0.24), 0.88, color, z=0.50)
            plate.disk((x, -0.24), 0.52, BLACK, z=0.54)
            plate.disk((x, -0.24), 0.24, ALLOY, z=0.58)
        plate.strip((-4.4, 0.62), (4.4, 0.62), CREAM, width=0.12, z=0.57)
    elif kind == "gear_cover":
        gear(plate, (-1.88, 0), 12, 1.40, color=IRON)
        gear(plate, (1.0, 0), 12, 1.40, color=IRON)
        plate.rect((2.46, 0), (1.88, 0.24), color, depth=0.22, z=0.59)
        plate.rect((3.26, 0), (0.36, 0.50), BLACK, depth=0.32, z=0.63)
        plate.disk((-1.88, 0), 0.32, ALLOY, z=0.64)
        plate.disk((1.0, 0), 0.32, ALLOY, z=0.64)
    elif kind == "settler":
        plate.rect((-0.60, 0.74), (5.9, 3.4), IRON, depth=0.49, z=0.36)
        plate.rect((-0.60, 0.74), (5.3, 2.8), ALLOY, depth=0.18, z=0.62)
        plate.rect((0.24, 0.74), (0.31, 2.67), color, depth=0.16, z=0.75)
        plate.rect((-4.30, 0.74), (0.48, 0.47), BLACK, depth=0.25, z=0.53)
        plate.rect((-3.45, 0.74), (0.35, 0.48), BRASS, depth=0.26, z=0.57)
    elif kind == "notch":
        for y in (-1.20, 1.30):
            plate.rect((0.44, y), (5.63, 0.66), IRON, depth=0.47, z=0.40)
            plate.strip((-2.29, y), (2.97, y), BLUE, width=0.14, z=0.70)
        plate.rect((2.70, 0.05), (0.85, 3.61), BLACK, depth=0.42, z=0.54)
        plate.rect((3.33, -0.02), (0.87, 0.24), ALLOY, depth=0.44, z=0.56)
    elif kind == "patch_cord":
        coil = [
            (-0.4 + 1.45 * cos(t * pi / 12), 0.35 + 1.45 * sin(t * pi / 12))
            for t in range(22)
        ]
        for a, b in zip(coil, coil[1:]):
            plate.strip(a, b, color, width=0.135, z=0.54)
        plate.strip(coil[-1], (2.62, -1.16), color, width=0.135, z=0.55)
        plate.disk((2.65, -1.18), 0.27, BLACK, z=0.59)
        plate.disk((2.65, -1.18), 0.13, ALLOY, z=0.63)
    elif kind == "trolley":
        plate.rect((-0.42, 0.39), (4.73, 2.49), IRON, depth=0.37, z=0.55)
        for x in (-2.25, 1.43):
            for y in (-0.99, 1.76):
                plate.disk((x, y), 0.43, BLACK, z=0.612)
                plate.disk((x, y), 0.23, ALLOY, z=0.65)
        plate.strip((2.50, 1.13), (3.62, 1.13), color, width=0.15, z=0.52)
        plate.strip((3.62, 1.13), (3.62, -0.26), color, width=0.15, z=0.52)
        plate.strip((3.62, -0.26), (2.50, -0.26), color, width=0.15, z=0.52)
    elif kind == "hook_pair":
        for x, finish in ((-1.7, BRASS), (1.98, BLUE)):
            plate.rect((x, 0.64), (0.76, 2.65), finish, depth=0.34, z=0.57)
            plate.rect((x + 0.38, 1.8), (1.33, 0.43), finish, depth=0.34, z=0.57)
        plate.disk((0.25, -0.87), 0.48, BLACK, z=0.67)
    elif kind == "shaft":
        plate.disk((0.65, 1.50), 0.66, color, z=0.40)
        plate.disk((0.65, 1.50), 0.30, BLACK, z=0.45)
        plate.rect((1.04, 1.50), (0.90, 0.22), color, depth=0.18, z=0.50)
    else:
        plate.rect((2.92, 0.95), (1.16, 2.52), color, depth=0.55, z=0.50)
        plate.rect((2.92, 1.48), (0.52, 0.80), BLACK, depth=0.51, z=0.54)
    return plate
