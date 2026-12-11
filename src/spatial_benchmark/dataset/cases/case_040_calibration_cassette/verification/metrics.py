"""Exact box certificates for finite-width sweeps and carrier aperture checks."""

from fractions import Fraction as Q
from itertools import product
from math import ceil, floor, hypot, sqrt

from spatial_benchmark.dataset.authoring.spec import Record

SECTIONS = 16


def axis_interval(a: list[int], b: list[int], c: list[int], t: Q) -> tuple[Q, Q]:
    return (
        (1 - t) * (a[0] - c[1]) + t * (b[0] - c[1]),
        (1 - t) * (a[1] - c[0]) + t * (b[1] - c[0]),
    )


def differences(
    line: list[list[list[int]]], ball: list[list[int]], t: Q
) -> list[tuple[Q, Q]]:
    a, b = line
    return [axis_interval(x, y, c, t) for x, y, c in zip(a, b, ball, strict=True)]


def clearance_cert(
    line: list[list[list[int]]], balls: list[list[list[int]]], radius: list[int]
) -> Record:
    lower = []
    indices = list(range(SECTIONS))
    for ball in balls:
        row = []
        for j in indices:
            left = differences(line, ball, Q(j, SECTIONS))
            right = differences(line, ball, Q(j + 1, SECTIONS))
            row.append(
                [
                    max(0, floor(min(a[0], b[0])), floor(-max(a[1], b[1])))
                    for a, b in zip(left, right, strict=True)
                ]
            )
        lower.append(row)
    minimum = min(sum(q * q for q in value) for row in lower for value in row)
    if minimum > radius[1] ** 2:
        return {
            "clear": True,
            "gaps": lower,
            "margin_squared": minimum - radius[1] ** 2,
        }

    best = None
    for ball_idx, ball in enumerate(balls):
        for j in range(1, 100):
            axes = differences(line, ball, Q(j, 100))
            peaks = [ceil(max(abs(x), abs(y))) for x, y in axes]
            key = (sum(q * q for q in peaks), ball_idx, j, peaks)
            best = key if best is None or key < best else best
    assert best is not None
    value, i, step, peaks = best
    if value < radius[0] ** 2:
        return {
            "clear": False,
            "ball": i,
            "time": [step, 100],
            "caps": peaks,
            "margin_squared": radius[0] ** 2 - value,
        }
    raise ValueError(
        f"Measured bands overlap the clearance boundary ({minimum},{value}) vs radius {radius}."
    )


def exact_cert(node: Record, scale: int, combined_radius: float) -> Record:
    def make(point: list[float]) -> list[list[int]]:
        return [[round(axis * scale)] * 2 for axis in point]

    balls = [make(p) for p in node["balls"]]
    guides = {
        letter: [make(p) for p in centers] for letter, centers in node["guides"].items()
    }
    radius = [round(combined_radius * scale)] * 2
    return {
        "balls": balls,
        "guides": guides,
        "radius_sum": radius,
        "certificates": {
            p: clearance_cert(g, balls, radius) for p, g in guides.items()
        },
    }


def guard_faces(source: Record, thickness_units: float) -> Record:
    scale = source["rational_units_per_grid_span"]
    thick = thickness_units * scale
    gauge = source["gauge_radius"][1]
    aperture = source["aperture_radius"][0]
    case = {}
    for name, (near, far) in source["guides"].items():
        slope = hypot(
            *[
                max(abs(a - b) for a, b in product(near[axis], far[axis])) / (5 * scale)
                for axis in (0, 2)
            ]
        )
        footprint = gauge * sqrt(1 + slope * slope) + thick * slope
        if aperture <= footprint:
            raise ValueError(f"Pass {name} does not visibly clear its two collars.")
        if any(
            band[0] - gauge <= 0 or band[1] + gauge >= 5 * scale
            for endpoint in (near, far)
            for axis, band in enumerate(endpoint)
            if axis != 1
        ):
            raise ValueError(f"Pass {name} fails sidewall guard.")
        case[name] = {
            "worst_slope": slope,
            "radius_with_thickness_mm": footprint * 100 / scale,
            "lower_bore_radius_mm": aperture * 100 / scale,
        }
    return case


def calculate(source: Record, thickness_units: float) -> Record:
    return source | {
        "certificates": {
            letter: clearance_cert(line, source["balls"], source["radius_sum"])
            for letter, line in source["guides"].items()
        },
        "carrier_bounds": guard_faces(source, thickness_units),
    }
