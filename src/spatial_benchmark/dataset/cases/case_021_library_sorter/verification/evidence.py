"""Measure the calibrated stop and mouth intervals from selected RGB bytes."""

from itertools import product
from math import ceil, floor
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_021_library_sorter.layout import (
    COLORS,
    MOUTH_Y,
    SIZE,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import original_images


Band = list[int]


def points(value: Any, expected: list[list[float]], count: int) -> list[list[float]]:
    if not isinstance(value, list) or len(value) != count or len(expected) != count:
        raise ValueError("Incomplete RGB observation chart.")
    if any(
        len(point) != 2
        or not all(
            4 < coordinate < SIZE[axis] - 4 for axis, coordinate in enumerate(point)
        )
        or any(
            abs(coordinate - evaluated) > 4
            for coordinate, evaluated in zip(point, physical, strict=True)
        )
        for point, physical in zip(value, expected, strict=True)
    ):
        raise ValueError(
            "A marked RGB feature disagrees with evaluated feature visibility."
        )
    return value


def span(value: float, radius: float) -> tuple[float, float]:
    return value - radius, value + radius


def interval(values: list[float], pad: float = 0) -> Band:
    return [floor(min(values) - pad), ceil(max(values) + pad)]


def chart_row(left: list[float], right: list[float]) -> tuple[float, float, float]:
    if abs(left[1] - right[1]) > 1.0:
        raise ValueError(
            "The chart edge is not horizontal at the native reading scale."
        )
    return (left[0] + right[0]) / 2, abs(right[0] - left[0]), (left[1] + right[1]) / 2


def shelf_coordinates(
    chart: list[list[float]], pixel: list[float]
) -> tuple[Band, Band]:
    center0, width0, row0 = chart_row(chart[0], chart[1])
    center1, width1, row1 = chart_row(chart[3], chart[2])
    px, py = pixel
    projected = [
        (v - v0) / (v1 - v0)
        for v, v0, v1 in product(span(py, 2.8), span(row0, 2.0), span(row1, 2.0))
    ]
    projected_band = (min(projected), max(projected))
    centers = [
        (1 - t) * a + t * b
        for t, a, b in product(projected_band, span(center0, 2.0), span(center1, 2.0))
    ]
    spans = [
        (1 - t) * a + t * b
        for t, a, b in product(projected_band, span(width0, 4.0), span(width1, 4.0))
    ]
    if min(spans) <= 0:
        raise ValueError("The registered lateral shelf scale could vanish.")
    xs = [
        (center - u) * 4930 / width
        for center, u, width in product(
            (min(centers), max(centers)), span(px, 2.8), (min(spans), max(spans))
        )
    ]
    ratios = [b / a for a, b in product(span(width0, 4.0), span(width1, 4.0))]
    front, back = MOUTH_Y
    ys = [
        front + (back - front) * t * q / (1 - t + t * q)
        for t, q in product(projected_band, (min(ratios), max(ratios)))
    ]
    return interval(xs, 16), interval(ys, 14)


def union(values: list[Band]) -> Band:
    return [min(b[0] for b in values), max(b[1] for b in values)]


def hue_patch(image: Image.Image, point: list[float]) -> tuple[float, float]:
    x, y = (round(p) for p in point)
    hsv = np.asarray(image.crop((x - 3, y - 3, x + 4, y + 4)).convert("HSV"))
    return float(np.median(hsv[..., 0])), float(np.median(hsv[..., 1]))


def recognizable(hue: float, saturation: float, letter: str) -> bool:
    if saturation < 48:
        return False
    if letter == "A":
        return hue < 15 or hue > 223
    limits = {"B": (48, 120), "C": (13, 43), "D": (141, 222)}
    lo, hi = limits[letter]
    return lo <= hue <= hi


def top_stops(row: Record, evaluated: Record) -> list[Band]:
    chart = points(row["fasteners"], evaluated["marks"]["chart"], 4)
    positions = points(row["caps"], evaluated["marks"]["cap_centers"], 3)
    if (
        not chart[0][0] < chart[1][0]
        or not positions[0][0] < positions[1][0] < positions[2][0]
    ):
        raise ValueError("The lid image does not provide the declared directed chart.")
    center0, width0, _ = chart_row(chart[0], chart[1])
    center1, width1, _ = chart_row(chart[3], chart[2])
    center_min, center_max = min(center0, center1) - 2.0, max(center0, center1) + 2.0
    width_min, width_max = min(width0, width1) - 4.0, max(width0, width1) + 4.0
    if width_min <= 0:
        raise ValueError("The lid chart has no positive width.")
    return [
        interval(
            [
                (u - c) * 4930 / w
                for u, c, w in product(
                    span(point[0], 2.0),
                    (center_min, center_max),
                    (width_min, width_max),
                )
            ],
            25,
        )
        for point in positions
    ]


def tray_mouths(
    image: Image.Image, row: Record, evaluated: Record
) -> dict[str, Record]:
    chart = points(row["fasteners"], evaluated["marks"]["chart"], 4)
    if chart[0][0] <= chart[1][0]:
        raise ValueError("The receiver image must resolve the opposite-facing frame.")
    bands = points(row["end_bands"], evaluated["marks"]["end_bands"], 3)
    if not bands[1][0] < bands[0][0] or not bands[2][1] > bands[1][1]:
        raise ValueError("The single brass band and pair do not match the rear chart.")
    brass, saturation = hue_patch(image, bands[0])
    if not 12 <= brass <= 50 or saturation < 35:
        raise ValueError("No brass end band at the reported location.")
    result = {}
    for letter in COLORS:
        corners = points(
            row["mouth_corners"][letter], evaluated["marks"]["mouths"][letter], 4
        )
        hue, saturation = hue_patch(image, row["colored_lip"][letter])
        if not recognizable(hue, saturation, letter):
            raise ValueError(
                f"Wrong or uncertain tray color at the reported {letter} mouth."
            )
        boxes = [shelf_coordinates(chart, corner) for corner in corners]
        result[letter] = {
            "left": union([boxes[i][0] for i in (0, 3)]),
            "right": union([boxes[i][0] for i in (1, 2)]),
            "front": union([boxes[i][1] for i in (0, 1)]),
            "back": union([boxes[i][1] for i in (2, 3)]),
        }
    return result


def empty_window(
    image: Image.Image, row: Record, evaluated: Record, role: int
) -> Record:
    count = 1 if role == 2 else 3
    notches = points(row["notches"], evaluated["marks"]["notches"], count)
    if evaluated["visible_tab_rays"] or len(evaluated["marks"]["notch_hits"]) != count:
        raise ValueError(
            "A negative view does not support absent tab at the visible recess."
        )
    for x, y in notches:
        patch = image.crop((round(x) - 2, round(y) - 2, round(x) + 3, round(y) + 3))
        if np.asarray(patch, dtype=float).mean() > 112:
            raise ValueError("A claimed dark witness cut has no visual support.")
    x0, y0, x1, y1 = row["recess_with_foreground"]
    if not (0 < x0 < x1 < SIZE[0] and 0 < y0 < y1 < SIZE[1]) or any(
        not (x0 < x < x1 and y0 < y < y1) for x, y in notches
    ):
        raise ValueError("The stated negative region does not cover the witness.")
    area = np.asarray(image.crop((x0, y0, x1, y1)).convert("HSV"))
    cyan = (area[..., 0] > 114) & (area[..., 0] < 154) & (area[..., 1] > 113)
    if int(cyan.sum()) > 18:
        raise ValueError("The aperture image contains a possible turquoise tab.")
    return {
        "notches": count,
        "turquoise_pixels": int(cyan.sum()),
        "recess_roi": [x0, y0, x1, y1],
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    annotation_path = root / "observations.json"
    annotations = read_json(annotation_path)
    audit_path = root / "private/omission-audit.json"
    audit = read_json(audit_path)
    captures = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    measured = {}
    for variant, images in original_images(root).items():
        if tuple(item["view"] for item in images) != SOURCE:
            raise ValueError(
                "The four governed source views must appear in role order."
            )
        for role, item in enumerate(images, 1):
            row = annotations["photos"][variant][str(role)]
            capture = captures[variant, role]
            if item["sha256"] != row["sha256"] or capture["sha256"] != item["sha256"]:
                raise ValueError("Observation marks refer to a different original.")
            with Image.open(root / item["path"]) as rgb:
                if rgb.size != SIZE or rgb.mode != "RGB":
                    raise ValueError("The proof requires the native RGB originals.")
                evidence = capture["data"]
                if role == 1:
                    stops = top_stops(row, evidence)
                elif role == 4:
                    mouths = tray_mouths(rgb, row, evidence)
                else:
                    absence = empty_window(rgb, row, evidence, role)
                    if role == 2:
                        east = absence
                    else:
                        west = absence
        # All mouths share the front-to-back midline in the public setup.
        mids = [
            [
                floor((b["front"][0] + b["back"][0]) / 2),
                ceil((b["front"][1] + b["back"][1]) / 2),
            ]
            for b in mouths.values()
        ]
        y = [max(b[0] for b in mids), min(b[1] for b in mids)]
        x = stops[1]
        if y[0] > y[1]:
            raise ValueError(
                "The mouths do not support one shared front-to-back midline."
            )
        fits = {
            letter: min(
                x[0] - 18 - bounds["left"][1],
                bounds["right"][0] - (x[1] + 18),
                y[0] - 18 - bounds["front"][1],
                bounds["back"][0] - (y[1] + 18),
            )
            for letter, bounds in mouths.items()
        }
        misses = {
            letter: max(bounds["left"][0] - (x[1] + 18), x[0] - 18 - bounds["right"][1])
            for letter, bounds in mouths.items()
        }
        possible = [letter for letter in COLORS if fits[letter] > 0]
        if len(possible) != 1 or any(
            misses[letter] <= 0 for letter in COLORS if letter not in possible
        ):
            raise ValueError(
                f"Originals do not separate the four outcomes: {variant}: {fits}, {misses}"
            )
        measured[variant] = {
            "stop_bands_mm": stops,
            "release_y_mm": y,
            "mouth_edge_bands_mm": mouths,
            "east": east,
            "west": west,
            "inside_margins_mm": fits,
            "lateral_miss_margins_mm": misses,
            "answer": possible[0],
        }

    for row in audit["comparisons"]:
        counter = captures["base", row["counter_view"]]
        primary = captures["base", row["original"]]
        if (
            row["reference_sha256"] != primary["sha256"]
            or row["counter_sha256"] != counter["sha256"]
        ):
            raise ValueError("The rendered omission audit is stale.")
    retained = [row for row in audit["comparisons"] if row["retained"]]
    if (
        len(retained) != 12
        or not 0 < audit["positive_interventions"]["2"]
        or not 0 < audit["positive_interventions"]["3"]
    ):
        raise ValueError("Coverage controls and matched omissions are required.")
    if any(
        row["mean_channel_delta"] > 0.035 or row["max_9px_mean"] > 2.0
        for row in retained
    ):
        raise ValueError("Retained views could expose an omitted optical change.")
    return {
        "annotation_sha256": sha(annotation_path.read_bytes()),
        "omission_audit_sha256": sha(audit_path.read_bytes()),
        "projection_scope": annotations["scope"],
        "metrology": measured,
        "retained_rgb": retained,
    }
