"""Conservative rational bounds for a two-circle elbow and shaft separation."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import isqrt
from typing import Self


@dataclass(frozen=True)
class Range:
    lo: Fraction
    hi: Fraction

    @classmethod
    def from_numbers(cls: type[Self], lo: int | Fraction, hi: int | Fraction) -> Self:
        return cls(Fraction(lo), Fraction(hi))

    def __add__(self: Self, other: Self) -> Self:
        return type(self)(self.lo + other.lo, self.hi + other.hi)

    def __neg__(self: Self) -> Self:
        return type(self)(-self.hi, -self.lo)

    def __sub__(self: Self, other: Self) -> Self:
        return self + -other

    def __mul__(self: Self, other: Self) -> Self:
        grid = [x * y for x in (self.lo, self.hi) for y in (other.lo, other.hi)]
        return type(self)(min(grid), max(grid))

    def divide(self: Self, other: Self) -> Self:
        if other.lo <= 0 <= other.hi:
            raise ValueError("The terminal socket cannot coincide with the pivot.")
        return self * type(self)(1 / other.hi, 1 / other.lo)

    def squared(self: Self) -> Self:
        left, right = self.lo**2, self.hi**2
        return type(self)(
            0 if self.lo <= 0 <= self.hi else min(left, right), max(left, right)
        )

    def sqrt(self: Self) -> Self:
        unit = 1_000_000
        lo = max(0, self.lo) * unit**2
        hi = self.hi * unit**2
        if hi < 0:
            raise ValueError("Circle intersections require nonnegative height.")
        return type(self)(
            Fraction(isqrt(lo.numerator // lo.denominator), unit),
            Fraction(isqrt(hi.numerator // hi.denominator) + 1, unit),
        )


def exact(x: int) -> Range:
    return Range.from_numbers(x, x)


def smallest(values: list[Range]) -> Range:
    return Range(min(v.lo for v in values), min(v.hi for v in values))


def largest(values: list[Range]) -> Range:
    return Range(max(v.lo for v in values), max(v.hi for v in values))


Point = tuple[Range, Range]
Bounds = tuple[Range, Range, Range, Range]


def separation(a: Point, b: Point, box: Bounds) -> Range:
    lo_x, hi_x, lo_y, hi_y = box

    def axis(x: Range, y: Range) -> Range:
        corners = ((v.lo, v.hi) for v in (*a, *b, x, y))
        values = [
            (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            for ax, ay, bx, by, cx, cy in product(*corners)
        ]
        return Range(min(values), max(values))

    cross = [axis(x, y) for x in (lo_x, hi_x) for y in (lo_y, hi_y)]
    return largest(
        [
            lo_x - largest([a[0], b[0]]),
            smallest([a[0], b[0]]) - hi_x,
            lo_y - largest([a[1], b[1]]),
            smallest([a[1], b[1]]) - hi_y,
            smallest(cross),
            -largest(cross),
        ]
    )


def expanded_box(box: Bounds, pad: int) -> Bounds:
    lo_x, hi_x, lo_y, hi_y = box
    radius = exact(pad)
    return lo_x - radius, hi_x + radius, lo_y - radius, hi_y + radius


def margins(
    length: Range, lip: Range, target: Point, box: Bounds, hub_pad: int
) -> tuple[Range, Range, Range]:
    x, y = target
    radius = x.squared() + y.squared()
    feasible = exact(4) * length.squared() - radius
    if feasible.hi < 0:
        return feasible, exact(-1), exact(-1)
    reach = feasible.divide(radius).sqrt()
    mid = exact(2)
    center = exact(0), exact(0)
    hubs = expanded_box(box, hub_pad)
    results = []
    for sign in (-1, 1):
        k = exact(sign) * reach
        elbow = ((x - y * k).divide(mid), (y + x * k).divide(mid))
        results.append(
            smallest(
                [
                    elbow[1] - lip,
                    separation(center, elbow, box),
                    separation(elbow, target, box),
                    separation(center, center, hubs),
                    separation(elbow, elbow, hubs),
                    separation(target, target, hubs),
                ]
            )
        )
    return feasible, results[0], results[1]
