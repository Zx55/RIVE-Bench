"""Read anchored colored marks and brightness structures from unchanged PNGs."""

from collections.abc import Callable
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from .bounds import Band

Mask = Callable[[np.ndarray], np.ndarray]


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def hue(name: str) -> Mask:
    def classify(array: np.ndarray) -> np.ndarray:
        red, green, blue = array.transpose(2, 0, 1)
        if name == "blue":
            return (blue > red + 65) & (blue > green + 33)
        if name == "amber":
            return (red > green + 23) & (green > blue + 48)
        if name == "teal":
            return (green > red + 65) & (blue > red + 55)
        if name == "rust":
            return (red > green + 60) & (green > blue + 8)
        if name == "purple":
            return (red > green + 40) & (blue > green + 48)
        if name == "cream":
            return (red > blue + 17) & (green > blue + 9) & (red > 206)
        if name == "dark":
            return array.max(axis=-1) < 95
        raise ValueError(f"Unrecognized hue {name!r}.")

    return classify


def center(
    image: np.ndarray,
    hint: list[float],
    radius: tuple[int, int],
    test: Mask,
) -> tuple[Fraction, Fraction]:
    x, y = map(round, hint)
    rx, ry = radius
    x0, y0 = max(0, x - rx), max(0, y - ry)
    binary = test(image[y0 : y + ry + 1, x0 : x + rx + 1])
    rows, cols = np.nonzero(binary)
    if len(rows) < 20:
        raise ValueError(f"Missing visible mark near {hint}.")
    return (
        Fraction(int(cols.max() + cols.min()) + 2 * x0, 2),
        Fraction(int(rows.max() + rows.min()) + 2 * y0, 2),
    )


def axis_at(
    target: Fraction,
    zero: Fraction,
    one: Fraction,
    lower: int | Fraction,
    upper: int | Fraction,
    allowance: int,
    *,
    target_extra: int = 0,
) -> Band:
    v = Band.around(target, allowance + target_extra)
    a, b = Band.around(zero, allowance), Band.around(one, allowance)
    if (b - a).lo <= 0 <= (b - a).hi:
        raise ValueError("The two image-chart references can overlap.")
    readings = [
        lower + (v0 - a0) / (b0 - a0) * (upper - lower)
        for v0, a0, b0 in product((v.lo, v.hi), (a.lo, a.hi), (b.lo, b.hi))
    ]
    return Band(min(readings), max(readings))
