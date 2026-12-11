"""Read the three native shot roles and matched alternatives from decoded RGB."""

from itertools import product
from math import ceil, floor, pi, sqrt
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
    ANCHORS,
    HEIGHTS,
    OPTIONS,
    SIZE,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import (
    FloorBounds,
    multiply,
    subtract,
)

Band = tuple[float, float]
RawPoint = tuple[float, float]
Box = tuple[Band, Band]
LABELS = {"base": "ADCB", "omit_1": "ADCB", "omit_2": "ADCB", "omit_3": "ACDB"}


def mask_components(
    mask: np.ndarray, minimum: int
) -> list[tuple[np.ndarray, RawPoint]]:
    entries, count = label(mask, structure=np.ones((3, 3), dtype=bool))
    sizes = np.bincount(entries.ravel())
    components = []
    for i in range(1, count + 1):
        if sizes[i] >= minimum:
            region = entries == i
            y, x = np.nonzero(region)
            components.append((region, (float(x.mean()), float(y.mean()))))
    return components


def open_cores(mask: np.ndarray, radius: int) -> np.ndarray:
    y, x = np.ogrid[-radius : radius + 1, -radius : radius + 1]
    return binary_opening(mask, structure=x * x + y * y <= radius * radius)


def channels(rgb: np.ndarray) -> np.ndarray:
    return rgb.astype(np.int16).transpose(2, 0, 1)


def floor_fit(
    rgb: np.ndarray, role: int, pad: float
) -> tuple[FloorBounds, list[list[float]]]:
    red, green, blue = channels(rgb)
    anchors = (red > 110) & (red > 1.83 * green) & (green > blue + 7)
    marks = sorted((p for _, p in mask_components(anchors, 85)), key=lambda p: p[1])
    if len(marks) < 8 or (role != 3 and len(marks) != 8):
        raise ValueError(f"Unexpected red grid mark count in role {role}: {len(marks)}")
    ordered = sorted(marks[:4]) + sorted(marks[-4:])
    visible_studs = sorted(ANCHORS[role], key=lambda p: (-p[1], p[0]))
    chart = [
        [u, v, x, y] for (u, v), (x, y) in zip(ordered, visible_studs, strict=True)
    ]
    fitted = FloorBounds.fit(chart, [pad] * 8)
    if fitted.calibration_residual > 0.02:
        raise ValueError(
            "Source warning: floor stud labels do not support one registration."
        )
    return fitted, chart


def bounds(chart: FloorBounds, pixel: RawPoint, pad: float) -> Box:
    return tuple(
        (float(lo + origin), float(hi + origin))
        for (lo, hi), origin in zip(
            chart.ground_band(list(pixel), pad), chart.tile_origin, strict=True
        )
    )


def snap(box: Box) -> list[list[int]]:
    return [[floor(1000 * lo), ceil(1000 * hi)] for lo, hi in box]


def shadows(rgb: np.ndarray) -> list[tuple[RawPoint, float]]:
    red, green, blue = channels(rgb)
    dark = ((red < 111) & (red > 58) & (red > green + 5) & (green > blue + 4)).astype(
        np.uint8
    )
    core = open_cores(dark, 9)
    result = []
    for region, center in mask_components(core, 2500):
        points = np.array(np.nonzero(region))
        area_ratio = points.shape[1] / (4 * pi * sqrt(np.linalg.det(np.cov(points))))
        result.append((center, float(area_ratio)))
    return sorted(result, key=lambda item: item[1])


def grid_cells(
    rgb: np.ndarray, chart: FloorBounds, label_order: str, pad: float
) -> Record:
    red, green, blue = channels(rgb)
    mask = (red < 111) & (green > red + 26) & (blue > red + 24)
    marks = sorted(
        (p for _, p in mask_components(mask, 6500)), key=lambda point: point[1]
    )
    if len(marks) != 4:
        raise ValueError("Four full tile marks are required in the cleared chart.")
    cells = {}
    for letter, pixel in zip(label_order, marks, strict=True):
        center = bounds(chart, pixel, pad)
        lower = [floor(lo) for lo, _ in center]
        if any(floor(hi) != edge for edge, (_, hi) in zip(lower, center, strict=True)):
            raise ValueError("A letter could belong to two tile cells.")
        cells[letter] = {"at": lower, "pixel": list(pixel), "center_band": snap(center)}
    return cells


def plate_origin(rgb: np.ndarray) -> RawPoint:
    red, green, blue = channels(rgb)
    blue_metal = ((red < 110) & (green > red + 14) & (blue > red + 20)).astype(np.uint8)
    blue_metal[:420] = 0
    ((region, _),) = mask_components(open_cores(blue_metal, 11), 3600)
    y, x = np.nonzero(region)
    return float((x.min() + x.max()) / 2), float((y.min() + y.max()) / 2)


def native_read(photos: list[Path], state: str, pad: float) -> Record:
    images = []
    for filename in photos:
        image = Image.open(filename).convert("RGB")
        if image.size != SIZE:
            raise ValueError("Native source dimensions differ from the fixed capture.")
        images.append(np.asarray(image))
    (cal, left), (target, middle), (finish, right) = [
        floor_fit(image, role, pad) for role, image in enumerate(images, 1)
    ]
    foot_px = plate_origin(images[0])
    ((cap_px, cap_shape),) = shadows(images[0])
    (triangle_px, tri_shape), (circle_px, circle_shape) = shadows(images[1])
    if cap_shape < 0.90 or circle_shape < 0.90 or tri_shape > 0.90:
        raise ValueError(
            f"Shadow tags are confused: {cap_shape}, {circle_shape}, {tri_shape}."
        )
    raw_points = [foot_px, cap_px, circle_px, triangle_px]
    rounded = [
        snap(bounds(fit, point, pad))
        for fit, point in zip((cal, cal, target, target), raw_points, strict=True)
    ]
    foot, cap, low_shadow, high_shadow = rounded
    # Bound in integer millitile units with outward division by the two-tile reference height.
    shift = [
        [floor(lo / 2), ceil(hi / 2)]
        for lo, hi in (
            subtract(tuple(tip), tuple(base))
            for tip, base in zip(cap, foot, strict=True)
        )
    ]
    endpoint_bounds = []
    for elevation, image_point in zip(
        HEIGHTS[1:], (low_shadow, high_shadow), strict=True
    ):
        endpoint_bounds.append(
            [
                list(
                    map(
                        int,
                        subtract(
                            tuple(axis),
                            multiply(tuple(step), (int(elevation), int(elevation))),
                        ),
                    )
                )
                for axis, step in zip(image_point, shift, strict=True)
            ]
        )
    outcomes = {}
    marks = grid_cells(images[2], finish, LABELS[state], pad)
    for k in OPTIONS:
        edges = marks[k]["at"]
        outcomes[k] = crosses_band(endpoint_bounds, edges)
    answer = "".join(k for k, v in outcomes.items() if v["crosses"])
    if len(answer) != 1:
        raise ValueError("Source bands fail to determine one option.")
    return {
        "answer": answer,
        "pixel_pad": pad,
        "mark_grids": [left, middle, right],
        "raw_points_px": [list(point) for point in raw_points],
        "foot": foot,
        "cap": cap,
        "low_shadow": low_shadow,
        "high_shadow": high_shadow,
        "shift": shift,
        "endpoints": endpoint_bounds,
        "marks": marks,
        "options": outcomes,
        "shape_area_moment_ratio": [cap_shape, circle_shape, tri_shape],
    }


def crosses_band(bounds: list[list[list[int]]], tile: list[int]) -> Record:
    start, last = bounds
    for axis, sign in product(range(2), (-1, 1)):
        edge = 1000 * (tile[axis] + (sign == 1))
        margin = (
            min(b[axis][0] for b in bounds) - edge
            if sign > 0
            else edge - max(b[axis][1] for b in bounds)
        )
        if margin > 0:
            return {
                "crosses": False,
                "axis": axis,
                "side": sign,
                "margin_mm": margin * 0.4,
            }
    best = (-1, 0)
    for numerator in range(1, 100):
        m = []
        for axis, edge in enumerate(tile):
            lo = (100 - numerator) * start[axis][0] + numerator * last[axis][0]
            hi = (100 - numerator) * start[axis][1] + numerator * last[axis][1]
            m.extend((lo - edge * 100000, (edge + 1) * 100000 - hi))
        best = max(best, (min(m), numerator))
    if best[0] <= 0:
        raise ValueError(f"None of the interior witnesses are robust for {tile}.")
    return {"crosses": True, "witness": best[1], "margin_mm": best[0] * 0.004}


def matches(a: Path, b: Path) -> Record:
    images = [
        np.asarray(Image.open(path).convert("RGB")).astype(np.int16) for path in (a, b)
    ]
    diff = np.max(np.abs(images[0] - images[1]), axis=2)
    return {
        "peak": int(diff.max()),
        "mean": float(diff.mean()),
        "changed": int((diff > 0).sum()),
        "above_8": int((diff > 8).sum()),
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    chosen = original_images(root)
    readings, files = {}, {}
    for state in LABELS:
        record = []
        if state in ("base", "omit_1"):
            variant = "base" if state == "base" else "twin"
            for index, item in enumerate(chosen[variant], 1):
                if item["view"] != index:
                    raise ValueError(
                        "Originals do not follow post, shadow, chart order."
                    )
                record.append((root / item["path"], captures[variant, index]["sha256"]))
        else:
            for index in range(1, 4):
                entry = captures["base", int(state[-1]) * 10 + index]
                record.append((root / entry["path"], entry["sha256"]))
        for path, digest in record:
            if sha(path.read_bytes()) != digest:
                raise ValueError(
                    "Native shadow evidence mismatches its recorded digest."
                )
        paths = [path for path, _ in record]
        files[state] = paths
        reading = native_read(paths, state, 3)
        if reading["answer"] != geometry["worlds"][state]["answer"]:
            raise ValueError("Native source and authored shadow geometry disagree.")
        readings[state] = reading | {"sha256": [digest for _, digest in record]}
    controls = {}
    for state in LABELS:
        if state == "base":
            continue
        rows = [matches(a, b) for a, b in zip(files["base"], files[state], strict=True)]
        for index, row in enumerate(rows, 1):
            if index == int(state[-1]):
                if row["above_8"] < 900:
                    raise ValueError(
                        "Changed role lacks a discernible visual intervention."
                    )
            elif row["mean"] > 0.035 or row["above_8"] > 100:
                raise ValueError(
                    f"Unresolved control difference at {state}/{index}: {row}"
                )
        controls[state] = rows
    return {
        "readings": readings,
        "native_matched_controls": controls,
        "scope": "Calibrated observed mark boxes and fixed tile chart, conditional on parallel sun and public tag heights.",
    }
