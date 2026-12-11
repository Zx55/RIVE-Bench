"""Read a signed planar similarity and transfer the blade endpoint uncertainty."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.spec import Record

R: TypeAlias = tuple[Fraction, Fraction]
Box: TypeAlias = tuple[R, R]
Point: TypeAlias = tuple[int, int]


def band(x: int, allowance: int) -> R:
    return Fraction(x - allowance), Fraction(x + allowance)


def mark(p: Point, allowance: int) -> Box:
    return band(p[0], allowance), band(p[1], allowance)


def add(a: R, b: R) -> R:
    return a[0] + b[0], a[1] + b[1]


def sub(a: R, b: R) -> R:
    return a[0] - b[1], a[1] - b[0]


def scale_pm(a: R, b: Fraction) -> R:
    return min(a[0] * b, a[1] * b), max(a[0] * b, a[1] * b)


def mul(a: R, b: R) -> R:
    values = tuple(x * y for x, y in product(a, b))
    return min(values), max(values)


def square(a: R) -> R:
    values = tuple(x * x for x in a)
    return Fraction(0) if a[0] <= 0 <= a[1] else min(values), max(values)


def divide(a: R, b: R) -> R:
    assert b[0] * b[1] > 0
    return mul(a, (1 / b[1], 1 / b[0]))


def midpoint(a: Box, b: Box) -> Box:
    return scale_pm(add(a[0], b[0]), Fraction(1, 2)), scale_pm(
        add(a[1], b[1]), Fraction(1, 2)
    )


def delta(a: Box, b: Box) -> Box:
    return sub(a[0], b[0]), sub(a[1], b[1])


def normalized_map(u: Box, v: Box) -> tuple[R, R]:
    """Solve a complex similarity that takes vector u to vector v."""
    assert u[0][0] > 0
    tangent = divide(u[1], u[0])
    horizontal = divide(v[0], u[0])
    vertical = divide(v[1], u[0])
    den = add((Fraction(1), Fraction(1)), square(tangent))
    return (
        divide(add(horizontal, mul(tangent, vertical)), den),
        divide(sub(vertical, mul(tangent, horizontal)), den),
    )


def transform(d: Box, o: Box, a: R, b: R) -> Box:
    x = sub(mul(a, d[0]), mul(b, d[1]))
    y = add(mul(a, d[1]), mul(b, d[0]))
    return add(o[0], x), add(o[1], y)


def xy_envelope(end_a: Box, end_b: Box) -> Box:
    return (
        (min(end_a[0][0], end_b[0][0]), max(end_a[0][1], end_b[0][1])),
        (min(end_a[1][0], end_b[1][0]), max(end_a[1][1], end_b[1][1])),
    )


def fit_margin(bounds: Box, limits: list[R]) -> Fraction:
    x, y = bounds
    x0, x1, y0, y1 = limits
    return min(x[0] - x0[1], x1[0] - x[1], y[0] - y0[1], y1[0] - y[1])


def exclusion_margin(bounds: Box, limits: list[R]) -> Fraction:
    x, y = bounds
    x0, x1, y0, y1 = limits
    return max(x0[0] - x[1], x[0] - x1[1], y0[0] - y[1], y[0] - y1[1])


def estimate(working: Record, service: Record, allowance: int) -> Record:
    def find(points: list[Point]) -> list[Box]:
        return [mark(x, allowance) for x in points]

    u = delta(*reversed(find(service["fixed_rail_screws"])))
    v = delta(*reversed(find(working["fixed_rail_screws"])))
    a, b = normalized_map(u, v)
    source = midpoint(*find(service["shoe_screws"]))
    destination = midpoint(*find(working["shoe_screws"]))
    ends = [
        transform(delta(p, source), destination, a, b)
        for p in find(service["blade_ends"])
    ]
    enclosure = xy_envelope(*ends)

    choices = {}
    selected = []
    for name, positions in working["mouths"].items():
        limits = [band(n, allowance) for n in positions]
        inside = fit_margin(enclosure, limits)
        excluded = exclusion_margin(enclosure, limits)
        if inside <= 0 and excluded <= 0:
            raise ValueError(f"The image bounds leave bin {name} unresolved.")
        if inside > 0:
            selected.append(name)
        choices[name] = {
            "fit_margin_px": round(float(inside), 4),
            "exclusion_margin_px": round(float(excluded), 4),
        }
    if len(selected) != 1:
        raise ValueError("The original-image sources do not support one bin.")
    return {
        "answer": selected[0],
        "radius_px": allowance,
        "envelope_px": [[floor(a * 1000), ceil(b * 1000)] for a, b in enclosure],
        "bins_px": {name: list(p) for name, p in working["mouths"].items()},
        "similarity_real_band": list(map(float, a)),
        "similarity_imaginary_band": list(map(float, b)),
        "options": choices,
    }
