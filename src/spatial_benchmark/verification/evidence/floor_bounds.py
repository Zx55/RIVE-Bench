"""Bound floor measurements over homographies fit to uncertain RGB grout marks."""

from dataclasses import dataclass
from itertools import product
from math import ceil, floor
from typing import Self

import numpy as np
from scipy.optimize import linprog

from spatial_benchmark.verification.evidence.metrology import ground_map, on_floor


Band = tuple[float, float]
PIXEL_SCALE = 1000.0
TILE_UNITS = 1000


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def subtract(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def multiply(a: Band, b: Band) -> Band:
    values = [x * y for x, y in product(a, b)]
    return min(values), max(values)


def divide(a: Band, b: Band) -> Band:
    if b[0] <= 0 <= b[1]:
        raise ValueError(
            "Pixel and calibration bounds do not resolve the floor intersection."
        )
    return multiply(a, (1 / b[1], 1 / b[0]))


@dataclass(frozen=True)
class FloorBounds:
    inequalities: np.ndarray
    limits: np.ndarray
    pixel_origin: np.ndarray
    tile_origin: np.ndarray
    nominal_inverse: np.ndarray
    calibration_residual: float

    @classmethod
    def fit(cls: type[Self], grid: list[list[float]], radii: list[float]) -> Self:
        samples = np.array(grid)
        origin_px = samples[:, :2].mean(axis=0)
        origin_tile = samples[:, 2:].mean(axis=0)
        px = (samples[:, :2] - origin_px) / PIXEL_SCALE
        xy = samples[:, 2:] - origin_tile
        rows, limits = [], []
        for (u, v), (x, y), radius in zip(px, xy, radii, strict=True):
            pixel_radius = radius / PIXEL_SCALE
            # Each projected grid point must lie in its annotated rectangle.
            rows.extend(
                (
                    (
                        x,
                        y,
                        1,
                        0,
                        0,
                        0,
                        -(u + pixel_radius) * x,
                        -(u + pixel_radius) * y,
                    ),
                    (
                        -x,
                        -y,
                        -1,
                        0,
                        0,
                        0,
                        (u - pixel_radius) * x,
                        (u - pixel_radius) * y,
                    ),
                    (
                        0,
                        0,
                        0,
                        x,
                        y,
                        1,
                        -(v + pixel_radius) * x,
                        -(v + pixel_radius) * y,
                    ),
                    (
                        0,
                        0,
                        0,
                        -x,
                        -y,
                        -1,
                        (v - pixel_radius) * x,
                        (v - pixel_radius) * y,
                    ),
                    (0, 0, 0, 0, 0, 0, -x, -y),
                )
            )
            limits.extend(
                (
                    u + pixel_radius,
                    -u + pixel_radius,
                    v + pixel_radius,
                    -v + pixel_radius,
                    1 - 1e-7,
                )
            )
        inverse, residual = ground_map(grid)
        return cls(
            np.array(rows), np.array(limits), origin_px, origin_tile, inverse, residual
        )

    def range_of(self: Self, coefficients: list[float], offset: float = 0) -> Band:
        limits = []
        for sign in (1, -1):
            opt = linprog(
                np.asarray(coefficients) * sign,
                A_ub=self.inequalities,
                b_ub=self.limits,
                bounds=[(None, None)] * 8,
                method="highs",
            )
            if not opt.success:
                raise ValueError(f"No bounded floor calibration: {opt.message}")
            limits.append(opt.fun * sign + offset)
        return limits[0] - 1e-8, limits[1] + 1e-8

    def span_over_pixels(
        self: Self,
        lo: float,
        hi: float,
        base: list[float],
        slope: list[float],
        offset_slope: float = 0,
    ) -> Band:
        bands = [
            self.range_of(
                [a + t * b for a, b in zip(base, slope, strict=True)], t * offset_slope
            )
            for t in (lo, hi)
        ]
        return min(band[0] for band in bands), max(band[1] for band in bands)

    def ground_band(self: Self, pixel: list[float], radius: float) -> tuple[Band, Band]:
        x0, y0 = on_floor(np.array([pixel]), self.nominal_inverse)[0] - self.tile_origin
        u, v = (np.asarray(pixel) - self.pixel_origin) / PIXEL_SCALE
        r = radius / PIXEL_SCALE
        u0, u1, v0, v1 = u - r, u + r, v - r, v + r
        slope_x = [0, 0, 0, 0, 0, 0, -1, 0]
        slope_y = [0, 0, 0, 0, 0, 0, 0, -1]
        a = self.span_over_pixels(u0, u1, [1, 0, 0, 0, 0, 0, 0, 0], slope_x)
        b = self.span_over_pixels(u0, u1, [0, 1, 0, 0, 0, 0, 0, 0], slope_y)
        c = self.span_over_pixels(v0, v1, [0, 0, 0, 1, 0, 0, 0, 0], slope_x)
        d = self.span_over_pixels(v0, v1, [0, 0, 0, 0, 1, 0, 0, 0], slope_y)
        slope = [0, 0, 0, 0, 0, 0, x0, y0]
        dx = self.span_over_pixels(u0, u1, [-x0, -y0, -1, 0, 0, 0, 0, 0], slope, 1)
        dy = self.span_over_pixels(v0, v1, [0, 0, 0, -x0, -y0, -1, 0, 0], slope, 1)
        det = subtract(multiply(a, d), multiply(b, c))
        x = divide(subtract(multiply(dx, d), multiply(b, dy)), det)
        y = divide(subtract(multiply(a, dy), multiply(dx, c)), det)
        return add(x, (x0, x0)), add(y, (y0, y0))

    def aligned_span(
        self: Self, first: list[float], second: list[float], axis: int, radius: float
    ) -> list[int]:
        """Bound distance along a witnessed common axle or jamb cross-section."""
        first_floor = self.ground_band(first, radius)
        weights = [
            self.range_of([0, 0, 0, 0, 0, 0, x, y], 1) for x, y in product(*first_floor)
        ]
        weight = min(band[0] for band in weights), max(band[1] for band in weights)
        end_px = (np.asarray(second) - self.pixel_origin) / PIXEL_SCALE
        r = radius / PIXEL_SCALE
        estimates = []
        for dimension in (0, 1):
            base = [0.0] * 8
            base[3 * dimension + axis] = 1
            slope = [0.0] * 8
            slope[6 + axis] = -1
            den = self.span_over_pixels(
                end_px[dimension] - r, end_px[dimension] + r, base, slope
            )
            if den[0] <= 0 <= den[1]:
                continue
            delta = (second[dimension] - first[dimension]) / PIXEL_SCALE
            projected = multiply((delta - 2 * r, delta + 2 * r), weight)
            estimates.append(span((0, 0), divide(projected, den)))
        if not estimates:
            raise ValueError("The aligned span is not observable in this camera.")
        lo = max(band[0] for band in estimates)
        hi = min(band[1] for band in estimates)
        if lo > hi:
            raise ValueError(
                "The marks do not agree on a common axle or cross-section."
            )
        return [lo, hi]


def span(left: Band, right: Band) -> list[int]:
    lo, hi = subtract(right, left)
    if hi < 0:
        lo, hi = -hi, -lo
    elif lo < 0:
        lo, hi = 0, max(-lo, hi)
    return [floor(TILE_UNITS * lo - 1e-5), ceil(TILE_UNITS * hi + 1e-5)]
