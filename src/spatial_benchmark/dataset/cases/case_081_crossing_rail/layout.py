"""Two constant-speed rail carriers and four fixed paving panels."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Mode = Literal["primary", "changed-start", "changed-second", "changed-panels"]
Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]
RED = (170, 65, 54)
BLUE = (66, 100, 156)
RAIL_END_X = 3850
RAIL_END_Y = 4200
REGISTERS = ((-2540, -310), (855, -310))


@dataclass(frozen=True)
class Panel:
    letter: str
    bounds: tuple[int, int, int, int]
    color: Color


PANELS = (
    Panel("A", (-2810, -2150, 321, 845), (177, 94, 68)),
    Panel("B", (-1125, -550, 313, 815), (76, 151, 145)),
    Panel("C", (-505, 690, -220, 785), (145, 105, 154)),
    Panel("D", (-1990, -1155, -760, 865), (193, 153, 76)),
)


def start(mode: Mode) -> tuple[int, int]:
    return (-7000 if mode == "changed-start" else -5000), -4000


def second(mode: Mode) -> tuple[int, int]:
    return (-4000 if mode == "changed-second" else -3000), -1000


def panels(mode: Mode) -> tuple[Panel, ...]:
    if mode != "changed-panels":
        return PANELS
    a, b, c, d = PANELS
    return Panel("A", b.bounds, a.color), Panel("B", a.bounds, b.color), c, d


def approach(mode: Mode) -> tuple[Fraction, tuple[Fraction, Fraction]]:
    x0, y0 = start(mode)
    x1, y1 = second(mode)
    u, v = x1 - x0, y1 - y0
    t = Fraction(-(x0 * u + y0 * v), u * u + v * v)
    x, y = Fraction(x0 + t * u, 2), Fraction(y0 + t * v, 2)
    assert 1 < t < min(Fraction(RAIL_END_X - x0, u), Fraction(RAIL_END_Y - y0, v))
    return t, (x, y)


def contains(panel: Panel, point: tuple[Fraction, Fraction]) -> bool:
    x, y = point
    xmin, xmax, ymin, ymax = panel.bounds
    return xmin < x < xmax and ymin < y < ymax


def answer(mode: Mode) -> str:
    _, point = approach(mode)
    return "".join(p.letter for p in panels(mode) if contains(p, point))


CASE_ID = "crossing_rail"
TITLE = "The crossing rail exhibit"
QUERY = "finite_closest_rail_midpoint"
QUESTION = (
    "The first two photos are one second apart. Each cart keeps the same speed and direction along its rail. "
    "The paving squares are 1 m. After the second photo and before either cart reaches its stop, "
    "which colored panel contains the midpoint between the center marks when the carts are closest in plan? Choose one."
)
OPTIONS = {
    "A": "The terracotta panel",
    "B": "The teal panel",
    "C": "The violet panel",
    "D": "The ochre panel",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 3, 4)
STATES: dict[str, Mode] = {"base": "primary", "twin": "changed-panels"}
PRIVATE: dict[int, tuple[int, Mode]] = {
    **{10 + role: (role, "changed-start") for role in (1, 2, 3, 4)},
    **{20 + role: (role, "changed-second") for role in (1, 2, 3, 4)},
}
COORDINATE_MARGIN = 20
PANEL_MARGIN = 12


def role_for(variant: str, identifier: int) -> tuple[int, Mode]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((-3.52, -2.37, 11), (-3.52, -2.37, 0), 5.30, 1692, 900),
        2: ((-3.52, -2.37, 11), (-3.52, -2.37, 0), 5.30, 1692, 900),
        3: ((-0.95, 0.10, 10), (-0.95, 0.10, 0), 2.60, 1490, 900),
        4: ((-5.83, 1.12, 1.22), (-6.51, 2.83, 0.44), 45, 1230, 960),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Crossing railway {identifier:02d}", eye, aim, 36)


def measurement_row(mode: Mode) -> Record:
    t, (x, y) = approach(mode)
    return {
        "first_mm": list(start(mode)),
        "second_mm": list(second(mode)),
        "panel_mm": {p.letter: list(p.bounds) for p in panels(mode)},
        "closest_seconds": [t.numerator, t.denominator],
        "midpoint_mm": [[q.numerator, q.denominator] for q in (x, y)],
        "answer": answer(mode),
    }


def geometry() -> Record:
    return {
        "states": {key: measurement_row(mode) for key, mode in STATES.items()},
        "controls": {
            mode: measurement_row(mode) for mode in ("changed-start", "changed-second")
        },
        "cart_centers_stop_bound_mm": [3450, 3800],
        "sample_interval_seconds": 1,
        "paving_square_mm": 1000,
        "coordinate_tolerance_mm": COORDINATE_MARGIN,
        "panel_tolerance_mm": PANEL_MARGIN,
    }
