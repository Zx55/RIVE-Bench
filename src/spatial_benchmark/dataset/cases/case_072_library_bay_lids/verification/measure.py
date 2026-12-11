"""Rectify the visible runner and read notch and footprint coordinate bands."""

from itertools import product
from math import ceil, floor

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import DEPTH, OPTIONS, RUNNER_X


Band = list[int]
Pixel = list[int]
PIXEL_RADIUS = 2
WARP_ALLOWANCE = 12


def homography(pixels: np.ndarray, planar: np.ndarray) -> np.ndarray:
    rows = []
    values = []
    for (u, v), (x, y) in zip(pixels, planar, strict=True):
        rows.extend(
            ((u, v, 1, 0, 0, 0, -x * u, -x * v), (0, 0, 0, u, v, 1, -y * u, -y * v))
        )
        values.extend((x, y))
    return np.append(np.linalg.solve(rows, values), 1).reshape((3, 3))


def candidates(anchors: list[Pixel]) -> np.ndarray:
    x0, x1 = RUNNER_X
    planar = np.array(((x0, 0), (x1, 0), (x1, DEPTH), (x0, DEPTH)))
    points = np.asarray(anchors)
    return np.asarray(
        [
            homography(
                points + PIXEL_RADIUS * np.asarray(deltas).reshape((4, 2)), planar
            )
            for deltas in product((-1, 1), repeat=8)
        ]
    )


def mark_band(maps: np.ndarray, point: Pixel) -> list[Band]:
    pixel_box = np.array(
        [
            (*np.array(point) + PIXEL_RADIUS * np.asarray(d), 1)
            for d in product((-1, 1), repeat=2)
        ]
    )
    coordinates = maps @ pixel_box.T
    assert np.min(np.abs(coordinates[:, 2, :])) > 1e-4
    samples = coordinates[:, :2, :] / coordinates[:, 2:3, :]
    lower = np.min(samples, axis=(0, 2))
    upper = np.max(samples, axis=(0, 2))
    return [
        [floor(lo) - WARP_ALLOWANCE, ceil(hi) + WARP_ALLOWANCE]
        for lo, hi in zip(lower, upper, strict=True)
    ]


def combine(left: Band, right: Band) -> Band:
    lo, hi = max(left[0], right[0]), min(left[1], right[1])
    if lo > hi:
        raise ValueError(
            f"The marked images disagree about the same coordinate: {left}, {right}."
        )
    return [lo, hi]


def measure(front: Record, rear: Record) -> Record:
    front_maps = candidates(front["runner_corners"])
    rear_maps = candidates(rear["runner_corners"])
    bands = {
        "front": mark_band(front_maps, front["notch"])[0],
        "rear": mark_band(rear_maps, rear["notch"])[0],
        "items": {},
    }
    for letter in OPTIONS:
        near_left, near_right = (
            mark_band(front_maps, p) for p in front["footprint_corners"][letter]
        )
        far_left, far_right = (
            mark_band(rear_maps, p) for p in rear["footprint_corners"][letter]
        )
        bands["items"][letter] = {
            "left": combine(near_left[0], far_left[0]),
            "right": combine(near_right[0], far_right[0]),
            "near": combine(near_left[1], near_right[1]),
            "far": combine(far_left[1], far_right[1]),
        }
    return bands
