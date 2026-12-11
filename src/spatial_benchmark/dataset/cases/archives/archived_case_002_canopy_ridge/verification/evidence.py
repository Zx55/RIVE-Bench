"""Bound the photographed rake profiles in a shared square-paving frame."""

from dataclasses import dataclass
from itertools import product
from math import ceil, floor, isfinite, sqrt

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    add,
    divide,
    multiply,
    subtract,
)

Vertex = tuple[Band, Band, Band]
SLAB_Y: Band = (-0.009, 0.009)
PAD_ALLOWANCE = 0.044


def constant(x: float) -> Band:
    return x, x


def scale(value: Band, factor: float) -> Band:
    return multiply(value, constant(factor))


def square(value: Band) -> Band:
    a, b = value
    return 0.0 if a <= 0 <= b else min(a * a, b * b), max(a * a, b * b)


def root(value: Band) -> Band:
    if value[0] <= 0:
        raise ValueError("Paving chart has an unbounded camera normalization.")
    return sqrt(value[0]), sqrt(value[1])


def outward(bounds: Band, allowance: float = 0.0, units: float = 1000) -> list[int]:
    return [
        floor((bounds[0] - allowance) * units - 1e-5),
        ceil((bounds[1] + allowance) * units + 1e-5),
    ]


def marked(mark: Record, size: tuple[int, int]) -> tuple[list[float], float]:
    x, y = mark["pixel"]
    r = mark["radius_px"]
    if (
        any(not isfinite(v) for v in (x, y, r))
        or not 0 < r <= 3.0
        or not (r < x < size[0] - r and r < y < size[1] - r)
        or not mark["review"].strip()
    ):
        raise ValueError("Invalid raw RGB anchor or uncertainty.")
    return [x, y], r


def lift(chart: FloorBounds, size: tuple[int, int]) -> Vertex:
    # Each linear expression is bounded over the correlated RGB feasible chart.
    cx, cy = (np.asarray(size, dtype=float) / 2 - chart.pixel_origin) / 1000
    a = tuple(
        chart.range_of(row)
        for row in (
            [1, 0, 0, 0, 0, 0, -cx, 0],
            [0, 0, 0, 1, 0, 0, -cy, 0],
            [0, 0, 0, 0, 0, 0, 1, 0],
        )
    )
    b = tuple(
        chart.range_of(row)
        for row in (
            [0, 1, 0, 0, 0, 0, 0, -cx],
            [0, 0, 0, 0, 1, 0, 0, -cy],
            [0, 0, 0, 0, 0, 0, 0, 1],
        )
    )
    f2 = divide(
        scale(add(multiply(a[0], b[0]), multiply(a[1], b[1])), -1), multiply(a[2], b[2])
    )
    common = root(add(divide(add(square(a[0]), square(a[1])), f2), square(a[2])))
    nz = divide(subtract(multiply(a[0], b[1]), multiply(a[1], b[0])), f2)
    # Back-projection raises through K * cross(K⁻¹ Hx, K⁻¹ Hy). Expanded here,
    # the focal factors exactly cancel from the first two terms.
    col_x = divide(
        add(subtract(multiply(a[1], b[2]), multiply(a[2], b[1])), scale(nz, cx)), common
    )
    col_y = divide(
        add(subtract(multiply(a[2], b[0]), multiply(a[0], b[2])), scale(nz, cy)), common
    )
    col_z = divide(nz, common)
    if col_y[0] > 0:
        return tuple(scale(col, -1) for col in (col_x, col_y, col_z))
    if col_y[1] >= 0:
        raise ValueError("The photograph does not resolve the upright orientation.")
    return col_x, col_y, col_z


def intersection(a: Band, b: Band) -> Band:
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    if lo > hi:
        raise ValueError("Independent visual registrations disagree.")
    return lo, hi


@dataclass(frozen=True)
class Rake:
    xsample: float
    line_corners: tuple[tuple[float, float], ...]
    z_coeff: Band

    def on_ground(self: "Rake", chart: FloorBounds, x: float) -> Band:
        bands = []
        X = x - chart.tile_origin[0]
        for y, (v, slope) in product(SLAB_Y, self.line_corners):
            Y = y - chart.tile_origin[1]
            w = slope * self.xsample - v
            bands.append(
                chart.range_of(
                    [-slope * X, -slope * Y, -slope, X, Y, 1, w * X, w * Y], w
                )
            )
        return min(b[0] for b in bands), max(b[1] for b in bands)


@dataclass(frozen=True)
class Profile:
    slopes: Band
    chart: FloorBounds
    rakes: tuple[Rake, ...]

    def at(self: "Profile", x: float) -> Band:
        estimates = [
            divide(scale(line.on_ground(self.chart, x), -1), line.z_coeff)
            for line in self.rakes
        ]
        result = estimates[0]
        for more in estimates[1:]:
            result = intersection(result, more)
        return result


def fit_profile(chart: FloorBounds, frame: Record, size: tuple[int, int]) -> Profile:
    z = lift(chart, size)
    points = [marked(mark, size) for mark in frame["rake"]]
    if len(points) < 4 or points[-1][0][0] - points[0][0][0] < 180:
        raise ValueError(
            "The two endpoints of a short roof sliver cannot support a slope."
        )
    lines, slopes = [], []
    for (p, r), (q, s) in (
        (points[0], points[-1]),
        (points[0], points[-2]),
        (points[1], points[-1]),
    ):
        first, last = (
            (np.asarray(p) - chart.pixel_origin) / 1000,
            (np.asarray(q) - chart.pixel_origin) / 1000,
        )
        radius_p, radius_q = r / 1000, s / 1000
        corners = tuple(
            (v, (end - v) / (last[0] - first[0]))
            for v, end in product(
                (first[1] - radius_p, first[1] + radius_p),
                (last[1] - radius_q, last[1] + radius_q),
            )
        )
        z_values = [
            subtract(
                subtract(z[1], scale(z[2], v)),
                scale(subtract(z[0], scale(z[2], first[0])), b),
            )
            for v, b in corners
        ]
        z_coeff = min(t[0] for t in z_values), max(t[1] for t in z_values)
        lines.append(Rake(first[0], corners, z_coeff))
        x_terms = [
            chart.range_of([-b, 0, 0, 1, 0, 0, b * first[0] - v, 0]) for v, b in corners
        ]
        slopes.append(
            divide(
                scale((min(t[0] for t in x_terms), max(t[1] for t in x_terms)), -1),
                z_coeff,
            )
        )
    observed = slopes[0]
    for more in slopes[1:]:
        observed = intersection(observed, more)
    return Profile(observed, chart, tuple(lines))


def floor_chart(frame: Record, size: tuple[int, int]) -> FloorBounds:
    rows, radii, marks = [], [], set()
    for anchor in frame["paving"]:
        xy, radius = marked(anchor, size)
        ij = tuple(anchor["joint_index"])
        if len(ij) != 2 or any(type(i) is not int for i in ij) or ij in marks:
            raise ValueError("Paving chart needs distinct whole grid joint indices.")
        marks.add(ij)
        rows.append([*xy, *(0.75 * i for i in ij)])
        radii.append(radius)
    if len(rows) < 14:
        raise ValueError(
            "Paving registration requires a spread of visible grid crossings."
        )
    chart = FloorBounds.fit(rows, radii)
    if chart.calibration_residual > 0.08:
        raise ValueError("Marked joints disagree with a planar square grid.")
    return chart


def floor_edge(
    chart: FloorBounds, size: tuple[int, int], mark: Record, axis: int
) -> Band:
    px, radius = marked(mark, size)
    band = chart.ground_band(px, radius)[axis]
    origin = float(chart.tile_origin[axis])
    return band[0] + origin, band[1] + origin
