"""Exact interval arithmetic for measured optical fixture coordinates."""

from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor
from typing import Self

Number = int | Fraction


@dataclass(frozen=True)
class Band:
    lo: Fraction
    hi: Fraction

    @classmethod
    def around(cls: type[Self], value: Number, error: Number = 0) -> Self:
        value, error = Fraction(value), Fraction(error)
        if error < 0:
            raise ValueError("An observation radius must be nonnegative.")
        return cls(value - error, value + error)

    def __add__(self: Self, other: "Band") -> "Band":
        return Band(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self: Self, other: "Band") -> "Band":
        return Band(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self: Self, other: "Band") -> "Band":
        values = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Band(min(values), max(values))

    def __truediv__(self: Self, other: "Band") -> "Band":
        if other.lo <= 0 <= other.hi:
            raise ValueError("A normalization denominator may be zero.")
        return self * Band(1 / other.hi, 1 / other.lo)

    def square(self: Self) -> "Band":
        endpoints = (self.lo**2, self.hi**2)
        lo = 0 if self.lo <= 0 <= self.hi else min(endpoints)
        return Band(Fraction(lo), max(endpoints))

    def meet(self: Self, other: "Band") -> "Band":
        return Band(max(self.lo, other.lo), min(self.hi, other.hi))

    def covers(self: Self, other: "Band") -> "Band":
        return Band(
            min(other.lo - self.lo, self.hi - other.hi),
            max(other.hi - self.lo, self.hi - other.lo),
        )

    def outward(self: Self, units: int) -> list[int]:
        return [floor(self.lo * units), ceil(self.hi * units)]

    def values(self: Self) -> list[float]:
        return [float(self.lo), float(self.hi)]


def absolute(v: Band) -> Band:
    return Band(
        0 if v.lo <= 0 <= v.hi else min(abs(v.lo), abs(v.hi)), max(abs(v.lo), abs(v.hi))
    )


def ranks(costs: dict[str, Band]) -> dict[str, Band]:
    return {
        key: least(*(b - a for k, b in costs.items() if k != key))
        for key, a in costs.items()
    }


def least(*values: Band) -> Band:
    return Band(min(v.lo for v in values), min(v.hi for v in values))


def greatest(*values: Band) -> Band:
    return Band(max(v.lo for v in values), max(v.hi for v in values))
