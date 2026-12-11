"""Measure marked original RGB floor features with conservative calibration bands."""

from math import ceil, floor
from typing import Literal

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    add,
    subtract,
)
from spatial_benchmark.verification.evidence.metrology import TileCamera

UNITS = 1_000
YAxis = Literal[0, 1]


def widen(band: Band, padding: float) -> Band:
    return band[0] - padding, band[1] + padding


def lattice(band: Band) -> list[int]:
    return [floor(UNITS * band[0]), ceil(UNITS * band[1])]


def mark_band(
    floor_map: FloorBounds,
    marks: Record,
    name: str,
    axis: YAxis,
    radius: float = 3,
    pad: float = 0,
) -> Band:
    band = floor_map.ground_band(list(marks[name]), radius)[axis]
    origin = float(floor_map.tile_origin[axis])
    return widen(add(band, (origin, origin)), pad)


def surface_rise(
    floor_map: FloorBounds,
    foot: list[float],
    top: list[float],
    image_size: list[int],
) -> list[float]:
    inverse = floor_map.nominal_inverse.copy()
    inverse[:, :2] /= 1_000
    camera = TileCamera.from_floor(
        np.linalg.inv(inverse), tuple(x / 2 for x in image_size)
    )
    height, residual = camera.rise(tuple(foot), tuple(top))
    return [abs(height), residual]


def measurements(data: Record) -> Record:
    records = {int(view): value for view, value in data["images"].items()}
    floor_maps = {
        view: FloorBounds.fit(row["grid"], [row["grid_radius"]] * len(row["grid"]))
        for view, row in records.items()
    }
    maps = {view: (floor_maps[view], row["marks"]) for view, row in records.items()}

    def bounds(view: int, point: str, axis: YAxis, pad: float = 0) -> Band:
        return mark_band(*maps[view], point, axis, pad=pad)

    def offset(view: int, before: str, after: str) -> Band:
        a = bounds(view, before, 1, 0.12)
        b = bounds(view, after, 1, 0.12)
        return subtract(b, a)

    closure = {
        "p0": bounds(1, "p0", 1, 0.09),
        "west": offset(5, "p0", "p1"),
        "north": offset(6, "p1", "p2"),
        "east": offset(7, "p2", "p3"),
        "rear": offset(8, "p3", "rearFoot"),
    }
    sum_range = (0.0, 0.0)
    for band in closure.values():
        sum_range = add(sum_range, band)
    closures = {key: lattice(value) for key, value in closure.items()}

    marker_points = {
        letter: [lattice(bounds(1, "pad" + letter, axis, 0.065)) for axis in (1, 0)]
        for letter in "ABCD"
    }
    front_bays = {
        row: [
            lattice(bounds(4, "foot" + row, 1, 0.060)),
            lattice(bounds(4, "foot" + row, 0, 0.105)),
        ]
        for row in ("5", "13")
    }

    opening_bands = {}
    lintels = {}
    for view in (2, 3):
        fit, marks = maps[view]
        aperture_bands = []
        for opening in range(1, 4):
            left = bounds(view, f"edge{opening}L", 1, 0.040)
            right = bounds(view, f"edge{opening}H", 1, 0.040)
            aperture_bands.append([lattice(left), lattice(right)])
        front = [bounds(view, f"edge2{edge}", 0, 0.025) for edge in ("L", "H")]
        back = [bounds(view, f"back2{edge}", 0, 0.025) for edge in ("L", "H")]
        depth = [
            lattice((min(p[0] for p in side), max(p[1] for p in side)))
            for side in sorted((front, back), key=lambda points: points[0][0])
        ]
        heights = [
            surface_rise(
                fit, marks[f"edge2{edge}"], marks[f"lintel2{edge}"], data["image_size"]
            )
            for edge in ("L", "H")
        ]
        lintels[str(view)] = heights
        opening_bands[str(view)] = {"gaps": aperture_bands, "faces": depth}

    fit, marks = maps[4]
    rise = {
        row: surface_rise(
            fit, marks["foot" + row], marks["disc" + row], data["image_size"]
        )
        for row in ("5", "13")
    }
    return {
        "closure": closures,
        "total": lattice(sum_range),
        "bays": front_bays,
        "markers": marker_points,
        "banks": opening_bands,
        "residuals": {
            str(view): item.calibration_residual for view, item in floor_maps.items()
        },
        "disc_height_estimates": rise,
        "lintel_estimates": lintels,
    }
