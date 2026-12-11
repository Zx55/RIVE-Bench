"""Metre-space layout and exact canopy profiles for all render states."""

from fractions import Fraction
from typing import Any

Point = tuple[float, float, float]
SCALE = 693000
EAVES = (-6.0, 6.0)
EAVE_HEIGHT = 3.0
ROOF_LENGTH = 7.0
PAD_X = {"A": -2.25, "B": -0.75, "C": 0.75, "D": 2.25}
PAD_HALF = 0.65
PAD_Y = (0.12, 3.10)
HEADER = ((-3.54, -3.28, 2.32), (3.54, -0.28, 6.47))
RIB_DEPTH = 0.083
RIBS = (0.0, 1.4, 2.8, 4.2, 5.6, 6.93)
CAMERA = {
    1: ((-4.9, -11.0, 2.13), (-0.98, 0.20, 3.25)),
    2: ((4.9, -11.0, 2.13), (0.98, 0.20, 3.25)),
}
STATES = {
    "base": (277200, 356400),
    "twin": (277200, 215600),
    "omit_left": (162000, 356400),
    "right_shallow": (277200, 126000),
    "right_steep": (277200, 609840),
}
CONTROL_VIEWS = {
    3: ("omit_left", 2),
    4: ("right_shallow", 1),
    5: ("right_steep", 1),
}


def intersection(state: tuple[int, int]) -> tuple[Fraction, Fraction]:
    left, right = state
    x = Fraction(6 * (right - left), left + right)
    return x, 3 + Fraction(left, SCALE) * (x + 6)


def strip(state: tuple[int, int], side: int) -> tuple[Point, Point]:
    x, z = map(float, intersection(state))
    return (EAVES[side], 0, EAVE_HEIGHT), (x, 0, z)


def answer(state: tuple[int, int]) -> str:
    x, _ = intersection(state)
    letters = [
        name
        for name, center in PAD_X.items()
        if abs(x - Fraction(str(center))) <= Fraction(str(PAD_HALF))
    ]
    if len(letters) != 1:
        raise ValueError("Exactly one pad must lie under the canopy ridge.")
    return letters[0]


def geometry() -> dict[str, Any]:
    return {
        "eaves_m": list(EAVES),
        "eave_height_m": EAVE_HEIGHT,
        "roof_length_m": ROOF_LENGTH,
        "rib_depth_m": RIB_DEPTH,
        "header_bounds_m": [list(bound) for bound in HEADER],
        "pad_centers_m": PAD_X,
        "pad_half_width_m": PAD_HALF,
        "pad_length_limits_m": list(PAD_Y),
        "slope_scale": SCALE,
        "slopes": {key: list(value) for key, value in STATES.items()},
        "paving_grid_m": 0.75,
    }
