"""Exact rational corner enclosure for the native orthographic pixel chart."""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cached_property
from itertools import combinations, product
from typing import Self

Point = tuple[float, float]
Band = tuple[Q, Q]
PointBand = tuple[Band, Band]


def uncertainty(value: float, radius: float) -> Band:
    q, r = Q(str(value)), Q(str(radius))
    return q - r, q + r


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Band, b: Band) -> Band:
    values = [x * y for x, y in product(a, b)]
    return min(values), max(values)


def div(a: Band, b: Band) -> Band:
    if b[0] <= 0 <= b[1]:
        raise ValueError("Pixel scale approaches zero.")
    return mul(a, (1 / b[1], 1 / b[0]))


@dataclass(frozen=True)
class AffineChart:
    anchors: dict[str, Point]
    radius: int
    metric: dict[str, Point]

    @cached_property
    def inverse_vertices(self: Self) -> list[list[tuple[Q, Q, Q, Q, Q, Q]]]:
        # Alternating determinants are multi-affine in uncertain pixel
        # ordinates. With a stable denominator sign, each inverse reading
        # is fractional-linear in each ordinate and hits its extrema at
        # vertices. A valid four-mark chart belongs to every triple chart.
        return [
            self._triple_vertices(anchor_set)
            for anchor_set in combinations(self.metric, 3)
        ]

    def _triple_vertices(
        self: Self, anchor_set: tuple[str, ...]
    ) -> list[tuple[Q, Q, Q, Q, Q, Q]]:
        bands = [
            uncertainty(axis, self.radius)
            for key in anchor_set
            for axis in self.anchors[key]
        ]
        (ox, oy), (ux, uy), (vx, vy) = [
            tuple(Q(str(axis)) for axis in self.metric[key]) for key in anchor_set
        ]
        result = []
        signs = set()
        for au, av, bu, bv, cu, cv in product(*bands):
            px, py = bu - au, bv - av
            qx, qy = cu - au, cv - av
            det = px * qy - py * qx
            if det == 0:
                raise ValueError(
                    "Calibration becomes singular inside the anchor bands."
                )
            signs.add(det > 0)
            a = ((ux - ox) * qy - (vx - ox) * py) / det
            b = ((vx - ox) * px - (ux - ox) * qx) / det
            c = ((uy - oy) * qy - (vy - oy) * py) / det
            d = ((vy - oy) * px - (uy - oy) * qx) / det
            result.append((a, b, ox - a * au - b * av, c, d, oy - c * au - d * av))
        if len(signs) != 1:
            raise ValueError("Calibration handedness changes within the anchor bands.")
        return result

    def map_box(self: Self, xy: PointBand, delta: bool) -> PointBand:
        bounds = []
        for matrix_vertices in self.inverse_vertices:
            x_vals, y_vals = [], []
            for u, v in product(*xy):
                for a, b, offx, c, d, offy in matrix_vertices:
                    x_vals.append(a * u + b * v + (0 if delta else offx))
                    y_vals.append(c * u + d * v + (0 if delta else offy))
            bounds.append(((min(x_vals), max(x_vals)), (min(y_vals), max(y_vals))))
        result = tuple(
            (max(row[i][0] for row in bounds), min(row[i][1] for row in bounds))
            for i in range(2)
        )
        if any(lo > hi for lo, hi in result):
            raise ValueError("The four photographed survey marks have no common chart.")
        return result

    def in_chart(self: Self, target: Point, extra: float = 0.0) -> PointBand:
        box = tuple(uncertainty(axis, self.radius + extra) for axis in target)
        return self.map_box(box, False)

    def vector_in_chart(
        self: Self, first: Point, last: Point, extra: float = 0.0
    ) -> PointBand:
        box = tuple(
            sub(
                uncertainty(b, self.radius + extra), uncertainty(a, self.radius + extra)
            )
            for a, b in zip(first, last, strict=True)
        )
        return self.map_box(box, True)
