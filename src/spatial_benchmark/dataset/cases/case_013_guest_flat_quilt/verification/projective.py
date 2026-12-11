"""Enclose rectified source marks with rational affine arithmetic."""

from dataclasses import dataclass
from fractions import Fraction as Q
from math import ceil, floor
from typing import Self

Point = tuple[int, int]
Variables = tuple[Q, ...]
ZEROS = (Q(0),) * 10


@dataclass(frozen=True)
class Affine:
    center: Q
    coefficients: Variables = ZEROS
    error: Q = Q(0)

    @classmethod
    def given(cls, coordinate: int, tolerance: int, index: int) -> Self:
        return cls(
            Q(coordinate),
            tuple(Q(tolerance) if i == index else Q(0) for i in range(10)),
        )

    def spread(self: Self) -> Q:
        return sum(map(abs, self.coefficients), self.error)

    def bounds(self: Self) -> tuple[int, int]:
        radius = self.spread()
        return floor(self.center - radius), ceil(self.center + radius)

    def __add__(self: Self, rhs: Self) -> Self:
        terms = tuple(
            a + b for a, b in zip(self.coefficients, rhs.coefficients, strict=True)
        )
        return type(self)(self.center + rhs.center, terms, self.error + rhs.error)

    def __neg__(self: Self) -> Self:
        return type(self)(
            -self.center, tuple(-v for v in self.coefficients), self.error
        )

    def __sub__(self: Self, rhs: Self) -> Self:
        return self + (-rhs)

    def __mul__(self: Self, rhs: Self) -> Self:
        terms = tuple(
            self.center * b + rhs.center * a
            for a, b in zip(self.coefficients, rhs.coefficients, strict=True)
        )
        cross_terms = self.spread() * rhs.spread()
        hidden = (
            abs(self.center) * rhs.error + abs(rhs.center) * self.error + cross_terms
        )
        return type(self)(self.center * rhs.center, terms, hidden)

    def inv(self: Self) -> Self:
        rad = self.spread()
        min_magnitude = abs(self.center) - rad
        if min_magnitude <= 0:
            raise ValueError("The projective chart approaches a pole.")
        inv = 1 / self.center
        linear = -(inv**2)
        terms = tuple(linear * v for v in self.coefficients)
        # The reciprocal Taylor remainder is delta² / (c² * (c + delta)).
        hidden = abs(linear) * self.error + rad**2 / (self.center**2 * min_magnitude)
        return type(self)(inv, terms, hidden)

    def __truediv__(self: Self, rhs: Self) -> Self:
        return self * rhs.inv()


def rectified(
    anchors: list[Point], mark: Point, radius: int, half_mm: int, point_extra: int = 0
) -> tuple[tuple[int, int], tuple[int, int]]:
    """Rectify a click using the independently clicked four corners of a square."""
    a0, a1, a2, a3, q = [
        tuple(
            Affine.given(axis, radius + (point_extra if i == 4 else 0), 2 * i + j)
            for j, axis in enumerate(point)
        )
        for i, point in enumerate([*anchors, mark])
    ]
    x0, y0 = a0
    x1, y1 = a1
    x2, y2 = a2
    x3, y3 = a3
    u, v = q
    dx1, dx2, dx3 = x1 - x2, x3 - x2, (x0 - x1) + (x2 - x3)
    dy1, dy2, dy3 = y1 - y2, y3 - y2, (y0 - y1) + (y2 - y3)
    cross = dx1 * dy2 - dx2 * dy1
    gx = (dx3 * dy2 - dx2 * dy3) / cross
    gy = (dx1 * dy3 - dx3 * dy1) / cross
    aa, bb, c = (x1 - x0) + gx * (x1 - u), (x3 - x0) + gy * (x3 - u), u - x0
    dd, ee, f = (y1 - y0) + gx * (y1 - v), (y3 - y0) + gy * (y3 - v), v - y0
    determinant = aa * ee - bb * dd
    x = (c * ee - bb * f) / determinant
    y = (aa * f - c * dd) / determinant
    dim, mid = Affine(Q(2 * half_mm)), Affine(Q(half_mm))
    return (x * dim - mid).bounds(), (y * dim - mid).bounds()
