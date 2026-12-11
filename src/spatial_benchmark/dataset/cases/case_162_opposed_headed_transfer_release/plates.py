"""Photographed keyed stops, physical ring sectors and startup cam pins."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Color,
    Plate,
    Point2,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    IRON,
    WOOD,
    arrow,
    tag,
)


def indexed_row(
    plate: Plate,
    field: str,
    label: str,
    origin: Point2,
    step: float,
    ticks: int,
    value: int,
    paint: Color,
) -> None:
    x, y = origin
    cal = Axis(field, "x", x, y - 0.31, step, ticks)
    plate.rect((x + step * ticks / 2, y), (step * ticks + 0.52, 0.41), IRON, z=0.32)
    cal.draw(plate, z=0.58)
    for i in range(ticks + 1):
        xx, _ = cal.point(i)
        plate.disk((xx, y), 0.13, BLACK, z=0.42)
        tag(plate, (xx, y - 0.67), str(i), size=0.26)
    xx, _ = cal.point(value)
    plate.disk((xx, y), 0.20, IRON, z=0.52)
    cal.read(plate, field, value, y, paint, z=0.62)
    tag(plate, (x + step * ticks / 2, y + 0.52), label, size=0.31)


def head_inserts(state: dict[str, int], head: str) -> Plate:
    plate = Plate(f"{head.title()} head inserts", 19, 13.8)
    tag(plate, (0, 5.88), f"{head.upper()} HEAD INSERTS", size=0.53)
    offset, paint = ("tooth", BLUE) if head == "north" else ("lever", AMBER)
    tag(plate, (-3.70, 4.82), "LOCAL STOP INDEX", size=0.38)
    tag(plate, (4.02, 4.82), "FIN OFFSET", size=0.38)
    for i, letter in enumerate("ABCD"):
        y = 3.54 - i * 2.53
        plate.rect((0.23, y - 0.14), (15.7, 2.13), WOOD, z=0.14)
        tag(plate, (-7.04, y + 0.13), letter, size=0.52)
        for field, x, name in (
            (letter + head, -5.7, "STOP"),
            (letter + offset, 2.0, "FIN"),
        ):
            indexed_row(plate, field, name, (x, y), 1.13, 3, state[field], paint)
    return plate


def _ring_point(theta: float, radius: float) -> Point2:
    return (-4.15 + radius * cos(theta), radius * sin(theta) - 0.28)


def ring_calibration(state: dict[str, int]) -> Plate:
    plate = Plate("Shared ring and head span calibration", 20, 13)
    tag(plate, (0, 5.31), "COMMON GUIDE RING", size=0.53)
    radius = 3.28
    plate.disk((-4.15, -0.28), 4.26, WOOD, z=0.22)
    plate.disk((-4.15, -0.28), 3.74, ALLOY, z=0.30)
    plate.disk((-4.15, -0.28), 2.82, WOOD, z=0.37)
    for i in range(4):
        angle = pi * (1 - i) / 2
        tag(plate, _ring_point(angle, 4.02), str(i), size=0.49, z=0.56)
        plate.strip(
            _ring_point(angle, 3.60), _ring_point(angle, 2.96), BLACK, width=0.07
        )
    tag(plate, (-4.15, -0.78), "CLOCKWISE", size=0.38)
    arrow(plate, (-5.13, 0.14), (-3.18, 0.14), BLACK, z=0.40)

    half_angle = pi * state["body_ticks"] / (4 * state["pitch_ticks"])
    for head, paint, text in (("north_start", BLUE, "N"), ("south_start", AMBER, "S")):
        theta = pi * (1 - state[head]) / 2
        shape = tuple(
            _ring_point(theta - half_angle + 2 * half_angle * i / 8, radius)
            for i in range(9)
        )
        for start, end in zip(shape[:-1], shape[1:], strict=True):
            plate.strip(start, end, paint, width=0.72, z=0.57)
        tag(plate, _ring_point(theta, radius), text, size=0.45, z=0.77)

    for field, label, y, paint in (
        ("north_start", "N START  (SLOT)", 3.28, BLUE),
        ("south_start", "S START  (SLOT)", 1.12, AMBER),
        ("pitch_ticks", "TICKS PER SLOT", -1.04, IRON),
        ("body_ticks", "HEAD WIDTH  (TIMING TICKS)", -3.20, IRON),
    ):
        indexed_row(plate, field, label, (1.82, y), 1.62, 4, state[field], paint)
    return plate


def drive_pins(state: dict[str, int]) -> Plate:
    plate = Plate("Engagement cam pins", 20, 13.8)
    tag(plate, (0, 5.88), "DRIVE ENGAGEMENT CAMS", size=0.53)
    tag(plate, (0, 4.79), "TICK OF ENGAGEMENT FROM POWER ON", size=0.37)
    for i, letter in enumerate("ABCD"):
        y = 3.52 - i * 2.52
        plate.rect((0.2, y - 0.1), (17.4, 2.12), WOOD, z=0.14)
        tag(plate, (-7.38, y + 0.10), letter, size=0.51)
        for head, paint, x in (("N", BLUE, -5.9), ("S", AMBER, 1.95)):
            field = f"{letter}_{head}_gate"
            indexed_row(plate, field, head, (x, y), 1.28, 4, state[field], paint)
    return plate
