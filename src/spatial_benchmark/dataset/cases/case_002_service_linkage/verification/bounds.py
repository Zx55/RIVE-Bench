"""Numerical enclosures for measured linkage and tray charts."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import hypot, sqrt

Point = tuple[float, float]
MARK = 1.5


@dataclass(frozen=True)
class Band:
    lo: float
    hi: float

    def __post_init__(self) -> None:
        assert self.lo <= self.hi

    @classmethod
    def mark(cls, value: float, radius: float = MARK) -> Band:
        return cls(value - radius, value + radius)

    def __add__(self, other: Band) -> Band:
        return Band(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other: Band) -> Band:
        return Band(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self, other: Band) -> Band:
        products = (
            self.lo * other.lo,
            self.lo * other.hi,
            self.hi * other.lo,
            self.hi * other.hi,
        )
        return Band(min(products), max(products))

    def __truediv__(self, other: Band) -> Band:
        assert other.lo * other.hi > 0
        return self * Band(1 / other.hi, 1 / other.lo)

    def square(self) -> Band:
        hi = max(self.lo * self.lo, self.hi * self.hi)
        lo = min(self.lo * self.lo, self.hi * self.hi) if self.lo * self.hi > 0 else 0
        return Band(lo, hi)

    def root(self) -> Band:
        assert self.lo >= 0
        return Band(sqrt(self.lo), sqrt(self.hi))

    def neg(self) -> Band:
        return Band(-self.hi, -self.lo)

    def absolute(self) -> Band:
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return self.neg()
        return Band(0, max(-self.lo, self.hi))


def const(value: float) -> Band:
    return Band(value, value)


def frame_chart(points: tuple[Point, ...]) -> tuple[Point, Point, Point]:
    a, b, c, d = points
    assert abs(a[0] - c[0]) <= 2.2 and abs(b[0] - d[0]) <= 2.2
    assert abs(a[1] - b[1]) <= 2.2 and abs(c[1] - d[1]) <= 2.2
    assert abs((d[0] - c[0]) - (b[0] - a[0])) <= 2.2
    assert abs((d[1] - b[1]) - (c[1] - a[1])) <= 2.2
    return a, b, c


def through_charts(
    values: tuple[float, ...], scale: Band, direction: int, radius: float
) -> Band:
    samples = []
    # The coordinate is separately fractional-linear in every scalar mark.
    # Registration denominators do not vanish inside the measured boxes.
    for u0, u1, v0, v1, v2, v3, w0, w1, point, pivot in product(
        *((value - radius, value + radius) for value in values)
    ):
        tray_coordinate = (point - w0) / (w1 - w0)
        registered = v2 + (v3 - v2) * tray_coordinate
        frame_coordinate = (registered - v0) / (v1 - v0)
        mounted = u0 + (u1 - u0) * frame_coordinate
        samples.append(direction * (mounted - pivot))
    return Band(min(samples), max(samples)) * scale


def gaps(
    rectangle: tuple[Band, Band, Band, Band],
    pucks: dict[str, tuple[Band, Band, Band]],
) -> tuple[dict[str, Band], str]:
    x0, x1, y0, y1 = rectangle
    assert x1.lo > x0.hi and y1.lo > y0.hi

    ratings = {}
    for option, (x, y, radius) in pucks.items():
        dx_lo = max(0, x0.lo - x.hi, x.lo - x1.hi)
        dx_hi = max(0, x0.hi - x.lo, x.hi - x1.lo)
        dy_lo = max(0, y0.lo - y.hi, y.lo - y1.hi)
        dy_hi = max(0, y0.hi - y.lo, y.hi - y1.lo)
        ratings[option] = Band(
            hypot(dx_lo, dy_lo) - radius.hi, hypot(dx_hi, dy_hi) - radius.lo
        )
    answer = "".join(sorted(option for option, gap in ratings.items() if gap.hi < 0))
    return ratings, answer


def horizontal(left: float, right: float, span: float) -> float:
    return (span * span + left * left - right * right) / (2 * span)


def height(left: float, right: float, span: float) -> float:
    return sqrt(left * left - horizontal(left, right, span) ** 2)


def intersection(left: Band, right: Band, span: Band) -> tuple[Band, Band]:
    wide_x = span / const(2) + (left.square() - right.square()) / (const(2) * span)
    assert 0 < wide_x.lo and wide_x.hi < min(left.lo, span.lo)

    # With the elbow between both outer pins, x increases in L and d
    # and decreases in R. Positive height increases in L and R, decreases in d.
    x = Band(
        horizontal(left.lo, right.hi, span.lo),
        horizontal(left.hi, right.lo, span.hi),
    )
    y = Band(
        height(left.lo, right.lo, span.hi),
        height(left.hi, right.hi, span.lo),
    )
    return x, y
