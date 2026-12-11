"""Read visible rulers, round film spots, and guide collars from the selected PNGs."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path

from spatial_benchmark.dataset.cases.case_040_calibration_cassette.layout import (
    record_for,
)

Band = tuple[Q, Q]
PixelBox = tuple[int, int, int, int]
AXIS_SRGB = ((250, 166, 36), (35, 215, 192), (182, 133, 245))
SCALE = 16000
PLANES = ((0, 1), (0, 2), (1, 2))
# Plaques read directly on the source. Sort as a chart by horizontal column
# before vertical tie breaking, rather than by raw edge noise.
SCREEN_LABELS = {2: "ADCB", 4: "CDBA"}


def limits(mask: np.ndarray) -> PixelBox:
    y, x = np.where(mask)
    return int(x.min()), int(y.min()), int(x.max()), int(y.max())


def calibrated_frame(
    rgb: np.ndarray, spec: Record
) -> tuple[float, float, float, float]:
    """Use the square zero cap center and triangular high-end tip."""
    h, w = rgb.shape[:2]
    hor = np.all(rgb == AXIS_SRGB[spec["axis_h"]], axis=-1)
    ver = np.all(rgb == AXIS_SRGB[spec["axis_v"]], axis=-1)
    row = int(hor.sum(axis=1).argmax())
    col = int(ver.sum(axis=0).argmax())
    hor_slice = hor[row - 2 : row + 3, :]
    ver_slice = ver[:, col - 2 : col + 3]
    h_left, _, h_right, _ = limits(hor_slice)
    _, v_top, _, v_bottom = limits(ver_slice)
    # Midpoint of the distinct square cap, read on a row/column off the thin rail.
    cap_y = row + 8
    hcap = np.where(hor[cap_y])[0]
    if spec["flip_h"]:
        zero = [x for x in hcap if x >= h_right - 22]
        far = h_left - 0.5
    else:
        zero = [x for x in hcap if x <= h_left + 22]
        far = h_right + 0.5
    vcap = [y for y in np.where(ver[:, col + 8])[0] if y >= v_bottom - 22]
    if (
        not zero
        or not vcap
        or not (0.64 * w < h_right - h_left < 0.69 * w)
        or not (0.78 * h < v_bottom - v_top < 0.85 * h)
    ):
        raise ValueError("Color-coded ruler caps were clipped or unreadable.")
    return (
        float((min(zero) + max(zero)) / 2),
        far,
        float((min(vcap) + max(vcap)) / 2),
        v_top - 0.5,
    )


def components(mask: np.ndarray, minimum: int) -> list[PixelBox]:
    tags, _ = label(mask)
    counts = np.bincount(tags.ravel())
    boxes = []
    for i, idx in enumerate(find_objects(tags), 1):
        if idx is not None and counts[i] >= minimum:
            y, x = idx
            boxes.append((x.start, y.start, x.stop - 1, y.stop - 1))
    return boxes


def ordinal_columns(box: PixelBox) -> tuple[int, float]:
    x0, y0, x1, y1 = box
    return round((x0 + x1) / 32), (y0 + y1) / 2


def interval(pixel: float, origin: float, end: float, tolerance: int) -> Band:
    p, a, b = map(lambda x: Q(str(x)), (pixel, origin, end))
    vertices = [
        5 * (px - x0) / (x5 - x0)
        for px, x0, x5 in product(
            (p - tolerance, p + tolerance),
            (a - tolerance, a + tolerance),
            (b - tolerance, b + tolerance),
        )
    ]
    return min(vertices), max(vertices)


def diam_radius(box: PixelBox, span: float, tolerance: int) -> Band:
    left, _, right, _ = box
    d = right - left + 1
    s = Q(str(span))
    return Q(5, 2) * (d - 2 * tolerance) / (s + 2 * tolerance), Q(5, 2) * (
        d + 2 * tolerance
    ) / (s - 2 * tolerance)


def union(bands: list[Band]) -> Band:
    return min(x[0] for x in bands), max(x[1] for x in bands)


def integers(band: Band) -> list[int]:
    return [floor(band[0] * SCALE), ceil(band[1] * SCALE)]


def projection(vec: tuple[int, int, int], axes: tuple[int, int]) -> tuple[int, int]:
    a, b = axes
    return vec[a], vec[b]


def covers(
    planes: dict[tuple[int, int], set[tuple[int, int]]],
) -> tuple[list[tuple[int, int, int]], list[int]]:
    candidates = [
        p
        for p in product(range(1, 5), repeat=3)
        if all(projection(p, axes) in seen for axes, seen in planes.items())
    ]
    solutions = [
        indices
        for indices in combinations(range(len(candidates)), 6)
        if all(
            {projection(candidates[i], axes) for i in indices} == seen
            for axes, seen in planes.items()
        )
    ]
    if len(solutions) != 1:
        raise ValueError(
            f"Three visible films do not determine one match: {len(solutions)}."
        )
    return candidates, list(solutions[0])


def read_view(path: Path, role: int, tolerance: int) -> Record:
    rgb = np.asarray(Image.open(path).convert("RGB"))
    spec = record_for(role)
    h0, h5, v0, v5 = calibrated_frame(rgb, spec)
    xmin, xmax = sorted((h0, h5))
    x0, x1, y0, y1 = ceil(xmin) + 5, floor(xmax) - 5, ceil(v5) + 5, floor(v0) - 5
    inside = np.zeros(rgb.shape[:2], dtype=bool)
    inside[y0:y1, x0:x1] = True
    r, g, b = rgb.transpose(2, 0, 1)
    film = spec["kind"] == "film"
    # Low positive attenuation threshold includes the outer spherical chord.
    candidates = inside & (
        (r > 68) & (g > 96) & (b > 96) if film else (r < 164) & (g < 170) & (b < 174)
    )
    boxes = components(candidates, 2000)
    seen = []
    for box in sorted(boxes, key=ordinal_columns):
        left, top, right, bottom = box
        spans = right - left + 1, bottom - top + 1
        if not (0.92 < spans[0] / spans[1] < 1.08):
            raise ValueError(f"{path}: misleading dark or bright component at {box}.")
        seen.append(
            (
                interval((left + right) / 2, h0, h5, tolerance),
                interval((top + bottom) / 2, v0, v5, tolerance),
            )
        )
    if len(boxes) != (6 if film else 4):
        raise ValueError(f"{path}: found {len(boxes)} registered features.")
    if film:
        radius_boxes = boxes
        radius_intervals = [diam_radius(box, abs(h5 - h0), tolerance) for box in boxes]
    else:
        gauge = (
            (r >= 241)
            & (g >= 178)
            & (g <= 190)
            & (b < 48)
            & (np.indices(r.shape)[1] > xmax + 25)
        )
        gauge_box = limits(gauge)
        # The carrier partially hides the rear (left) edge of the yellow reference.
        # Its rounded tip remains fully visible. Read that center and the right edge.
        tip_profiles = [
            np.where(gauge[y])[0] for y in range(gauge_box[1], gauge_box[1] + 6)
        ]
        centers = [(a[0] + a[-1]) / 2 for a in tip_profiles]
        center_px = Q(str(sum(centers) / len(centers)))
        outer_px = Q(gauge_box[2]) + Q(1, 2)
        span = Q(str(abs(h5 - h0)))
        radius_intervals = [
            (
                5 * (outer_px - center_px - 2 * tolerance) / (span + 2 * tolerance),
                5 * (outer_px - center_px + 2 * tolerance) / (span - 2 * tolerance),
            )
        ]
        radius_boxes = [gauge_box]
    return {
        "features": seen,
        "boxes": boxes,
        "calibration": [h0, h5, v0, v5],
        "radius": radius_intervals,
        "radius_boxes": radius_boxes,
        "aperture_radii": []
        if film
        else [diam_radius(box, abs(h5 - h0), tolerance) for box in boxes],
    }


def read_packet(root: Path, records: list[Record], tolerance: int = 3) -> Record:
    measurements = {}
    bands: dict[tuple[int, int], list[Band]] = defaultdict(list)
    projections = {}
    guides = {}
    ball_radii = []
    gauge_radii = []
    apertures = []
    for record in records:
        role = record["view"]
        spec = record_for(role)
        path = image_path(root, record["path"])
        content = path.read_bytes()
        if sha(content) != record["sha256"]:
            raise ValueError("Source bytes changed.")
        seen = read_view(path, role, tolerance)
        measurements[str(role)] = {
            "sha256": record["sha256"],
            "calibration": seen["calibration"],
            "feature_pixel_boxes": [list(x) for x in seen["boxes"]],
            "radius_pixel_boxes": [list(x) for x in seen["radius_boxes"]],
        }
        if spec["kind"] == "film":
            axes = (spec["axis_h"], spec["axis_v"])
            local = set()
            for pair in seen["features"]:
                keys = []
                for axis, band in zip(axes, pair, strict=True):
                    key = round(sum(band) / 2)
                    if not 1 <= key <= 4 or not key - Q(1, 4) < band[0] <= band[
                        1
                    ] < key + Q(1, 4):
                        raise ValueError(
                            "A visible coordinate band spans two possible source rows."
                        )
                    bands[axis, key].append(band)
                    keys.append(key)
                local.add(tuple(keys))
            if len(local) != 6:
                raise ValueError("The visible projection must resolve all six spots.")
            projections[axes] = local
            ball_radii.extend(seen["radius"])
        else:
            end = spec["end"]
            y = [5 * end * SCALE] * 2
            guides[end] = {
                letter: [integers(x), y, integers(z)]
                for letter, (x, z) in zip(
                    SCREEN_LABELS[role], seen["features"], strict=True
                )
            }
            gauge_radii.extend(seen["radius"])
            apertures.extend(seen["aperture_radii"])

    candidates, used = covers(projections)
    band_coords = {key: integers(union(value)) for key, value in bands.items()}
    balls = [
        [band_coords[axis, v] for axis, v in enumerate(candidates[i])] for i in used
    ]
    radius_ball = integers(union(ball_radii))
    radius_gauge = integers(union(gauge_radii))
    radius_sum = [a + b for a, b in zip(radius_ball, radius_gauge, strict=True)]
    return {
        "pixel_allowance": tolerance,
        "rational_units_per_grid_span": SCALE,
        "films": [[list(pair) for pair in sorted(projections[p])] for p in PLANES],
        "candidates": [list(entry) for entry in candidates],
        "used": used,
        "bands": [
            [band_coords.get((axis, key), [0, 0]) for key in range(1, 5)]
            for axis in range(3)
        ],
        "balls": balls,
        "guides": {letter: [guides[0][letter], guides[1][letter]] for letter in "ABCD"},
        "ball_radius": radius_ball,
        "gauge_radius": radius_gauge,
        "radius_sum": radius_sum,
        "aperture_radius": integers(union(apertures)),
        "measurements": measurements,
    }
