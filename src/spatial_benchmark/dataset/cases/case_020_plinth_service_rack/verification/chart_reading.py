"""Measure the signed planar chart and radial bounds from the source pixels."""

from itertools import permutations
from math import ceil, dist, floor, sqrt
from typing import Any

import numpy as np

from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import (
    LOCATOR_MARKS,
)

POINT_READ_ERROR = 2
SPAN_ERROR = 2 * POINT_READ_ERROR * sqrt(2)
REFERENCE_MM = LOCATOR_MARKS[1][0] - LOCATOR_MARKS[0][0]
Bound = tuple[int, int]
Pixel = tuple[float, float]


def channel(image: np.ndarray, feature: str) -> np.ndarray:
    if feature == "pin":
        return image[:, :, 0] - image[:, :, 2]
    luma = image.mean(axis=2)
    return -luma if feature == "bore" else luma


def four_edges(
    image: np.ndarray, seed: list[float], radius: float, feature: str
) -> list[list[int]]:
    values = channel(image, feature)
    x, y = map(round, seed)
    points = []
    pad = 4
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        # Classify the local transition inside and outside the pictured rim.
        samples = []
        for d in range(max(1, round(radius) - pad - 2), round(radius) + pad + 3):
            u, v = x + d * dx, y + d * dy
            samples.append((d, u, v, float(values[v, u])))
        candidates = [
            (float(a[3] - b[3]), a[1] + dx, a[2] + dy)
            for a, b in zip(samples, samples[2:])
        ]
        contrast, u, v = max(candidates)
        if contrast < (28 if feature == "bore" else 16):
            raise ValueError(
                f"Indistinct {feature} transition at {seed}: {contrast:.1f}."
            )
        points.append([u, v])
    return points


def center(edges: list[list[int]]) -> Pixel:
    return ((edges[0][0] + edges[1][0]) / 2, (edges[2][1] + edges[3][1]) / 2)


def signed_point(point: Pixel, o: complex, d: complex) -> dict[str, Any]:
    span = abs(d)
    ratio = (complex(*point) - o) / d
    normalized = REFERENCE_MM * ratio.conjugate()
    normalized += complex(0, LOCATOR_MARKS[0][1])
    error = REFERENCE_MM * SPAN_ERROR * (1 + abs(ratio)) / (span - SPAN_ERROR)
    return {
        "center_mm": [round(normalized.real, 4), round(normalized.imag, 4)],
        "center_error_mm": ceil(1000 * error) / 1000,
    }


def read_chart(image: np.ndarray, row: dict[str, Any], gauge: bool) -> dict:
    loc_edges = [four_edges(image, pt, 11.3, "locator") for pt in row["locators"]]
    locators = [center(edges) for edges in loc_edges]
    if any(
        dist(pt, seed) > 2 for pt, seed in zip(locators, row["locators"], strict=True)
    ):
        raise ValueError(
            "An RGB square center fails the corresponding marked datum projection."
        )
    left, right = (complex(*point) for point in locators)
    o, d = (left + right) / 2, right - left
    span = abs(d)
    if span - SPAN_ERROR <= 278:
        raise ValueError(
            "Locating marks are too close together for a calibrated reading."
        )
    arrow = row["orientation_px"]
    flat = [((complex(*p) - o) / d).conjugate().imag for p in arrow]
    gains = []
    for u, v in arrow:
        x, y = round(u), round(v)
        stripe = image[y - 1 : y + 2, x - 2 : x + 3].mean()
        patch = max(
            image[y - 1 : y + 2, x + dx - 2 : x + dx + 3].mean() for dx in (-22, 22)
        )
        gain = float(patch - stripe)
        if gain < 35:
            raise ValueError(
                f"Signed alignment arrow contrast is inadequate on {row['name']}."
            )
        gains.append(round(gain, 3))
    if not flat[1] > flat[0] > 0.60:
        raise ValueError(
            "Arrow must point away from the locator baseline in the signed chart."
        )

    circles = []
    for circle in row["circles"]:
        rim = circle["rim_px"]
        edge_points = four_edges(
            image, circle["center_px"], dist(*rim) / 2, "pin" if gauge else "bore"
        )
        reading = center(edge_points)
        if any(
            abs(observed - predicted) > POINT_READ_ERROR
            for observed, predicted in zip(reading, circle["center_px"], strict=True)
        ):
            raise ValueError(
                f"Raw circle center disagrees with the mesh witness for {row['name']}."
            )
        spread = [dist(*pair) for pair in (edge_points[:2], edge_points[2:])]
        if abs(spread[0] - spread[1]) > 3:
            raise ValueError(
                "Opposite raw rim marks must measure a round shaft or socket."
            )
        low = max(
            0,
            floor(
                REFERENCE_MM * (min(spread) - SPAN_ERROR) / (2 * (span + SPAN_ERROR))
            ),
        )
        high = ceil(
            REFERENCE_MM * (max(spread) + SPAN_ERROR) / (2 * (span - SPAN_ERROR))
        )
        contrast = {}
        if gauge:
            x, y = map(round, reading)
            head = image[y - 1 : y + 2, x - 1 : x + 2].mean()
            neighbors = [
                image[v, u].mean()
                for u, v in (
                    (edge_points[0][0] - 5, y),
                    (edge_points[1][0] + 5, y),
                    (x, edge_points[2][1] - 5),
                    (x, edge_points[3][1] + 5),
                )
            ]
            gain = round(float(min(neighbors) - head), 3)
            if gain < 32:
                raise ValueError(f"Pin head lacks visible contrast on {row['name']}.")
            contrast["pin_head_luma_gain"] = gain
        circles.append(
            {
                "center_px": list(reading),
                "rim_marks_px": edge_points,
                "radius_interval_mm": [low, high],
                **signed_point(reading, o, d),
                **contrast,
            }
        )
    return {
        "name": row["name"],
        "locators_px": [list(point) for point in locators],
        "locator_edge_marks_px": loc_edges,
        "arrow_tail_head_px": arrow,
        "arrow_luma_gains": gains,
        "part_badge_region_px": row["badge_px"],
        "circles": circles,
    }


def chart(image: np.ndarray, witness: dict[str, Any], gauge: bool) -> list[dict]:
    return [read_chart(image, row, gauge) for row in witness["charts"]]


def separation(a: dict, b: dict) -> Bound:
    nominal = dist(a["center_mm"], b["center_mm"])
    allowance = a["center_error_mm"] + b["center_error_mm"] + 0.001
    return floor(max(0, nominal - allowance)), ceil(nominal + allowance)


def gauge_fit(holes: dict, gauge: dict) -> dict:
    readings = holes["circles"]
    pins = gauge["circles"]
    pairings = []
    for permutation in permutations(readings):
        distances = [separation(a, b) for a, b in zip(pins, permutation, strict=True)]
        pairings.append([max(d[0] for d in distances), max(d[1] for d in distances)])
    best = [min(p[0] for p in pairings), min(p[1] for p in pairings)]
    low = min(h["radius_interval_mm"][0] for h in readings) - max(
        p["radius_interval_mm"][1] for p in pins
    )
    high = max(h["radius_interval_mm"][1] for h in readings) - min(
        p["radius_interval_mm"][0] for p in pins
    )
    good = low - best[1]
    bad = best[0] - high
    # A whole millimetre of buffer covers regular 128-facet mesh roundness.
    if max(good, bad) < 12 or low <= 0:
        raise ValueError(
            f"Measured fits need at least 12 mm of conservative separation: {best}, {low}, {high}."
        )
    return {
        "mismatch_mm": best,
        "clearance_mm": [low, high],
        "two_assignments_mm": pairings,
        "margin_mm": max(good, bad),
        "fits": good > 0,
    }
