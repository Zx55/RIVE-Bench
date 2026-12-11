"""Read physical liner deposits, eyes, inlay edges, and the two RGB scales."""

from fractions import Fraction as Q
from math import ceil, floor, hypot
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.geometry import (
    LAYOUT,
    OPTIONS,
    Record,
)
from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.layout import (
    LINER_CORNERS,
)
from .chart import AffineChart, Band, Point, PointBand, add, div, mul, sub, uncertainty

PLAN = {
    "nw": (-752, 752),
    "ne": (752, 752),
    "se": (752, -752),
    "sw": (-752, -752),
}
CLIP = {name: tuple(u * 1000 for u in xy) for name, xy in LINER_CORNERS.items()}


def decode(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.mode != "RGB":
            raise ValueError("A native capture must decode as RGB.")
        return np.array(image, dtype=np.float64)


def crop(
    image: np.ndarray, expected: Point, radius: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x, y = expected
    a, b = max(0, floor(x - radius)), max(0, floor(y - radius))
    c, d = min(image.shape[1], ceil(x + radius)), min(image.shape[0], ceil(y + radius))
    yy, xx = np.mgrid[b:d, a:c]
    return image[b:d, a:c], xx + 0.5, yy + 0.5


def centroid(image: np.ndarray, expected: Point, radius: float, feature: str) -> Point:
    patch, xx, yy = crop(image, expected, radius)
    x, y = expected
    dist = np.hypot(xx - x, yy - y)
    mask = dist <= radius
    r, g, b = patch.transpose(2, 0, 1)
    lum = (r + g + b) / 3
    if feature == "silver":
        # The bright cap is bounded by a visibly darker metal washer.
        core = np.median(lum[dist < max(2.0, radius * 0.36)])
        good = lum > core - 13
        mask &= dist < radius * 0.94
    elif feature == "ruler":
        good = lum < (float(np.percentile(lum[mask], 20)) + 10)
    elif feature == "red":
        good = (r - g > 17) & (r - b > 18)
    elif feature == "teal":
        good = (g - r > 12) & (b - r > 10)
    elif feature == "graphite":
        good = lum < float(np.median(lum[mask])) + 7
    elif feature == "tide":
        good = (r - b > 21) & (r - g > 1.5)
    elif feature == "brass":
        good = (r - b > 27) & (r - g > 8) & (g - b > 14)
    else:
        raise ValueError(f"Unknown feature {feature}")

    keep = good & mask
    if np.count_nonzero(keep) < 6:
        raise ValueError(f"Cannot locate {feature} in native neighborhood {expected}.")
    found = float(xx[keep].mean()), float(yy[keep].mean())
    limit = 5.0 if feature in {"tide", "brass"} else 3.7
    if hypot(found[0] - x, found[1] - y) > limit:
        raise ValueError(
            f"{feature} differs from the camera witness at {expected}: {found}"
        )
    return tuple(round(x, 5) for x in found)


def band_record(band: Band) -> list[int]:
    return [floor(band[0]), ceil(band[1])]


def box_record(box: PointBand) -> list[list[int]]:
    return [band_record(band) for band in box]


def pad(band: Band, extra: float) -> Band:
    q = Q(str(extra))
    return band[0] - q, band[1] + q


def band_value(value: float) -> Band:
    q = Q(str(value))
    return q, q


def simple_map(chart: AffineChart, pixels: np.ndarray) -> np.ndarray:
    # Used only to choose visible edge witnesses. The proof uses chart enclosures.
    basis = np.array([(*chart.anchors[key], 1) for key in chart.metric])
    coords = np.array([chart.metric[key] for key in chart.metric])
    inverse, *_ = np.linalg.lstsq(basis, coords, rcond=None)
    return np.c_[pixels, np.ones(len(pixels))] @ inverse


def chart(
    image: np.ndarray, row: Record, metric: dict[str, Point], tolerance: int
) -> AffineChart:
    ppm = row["size_px"][0] / row["frame_scale_m"]
    points = {
        key: centroid(image, value, 0.0165 * ppm, "silver")
        for key, value in row["witness_pixels"]["survey_xyz"].items()
    }
    return AffineChart(points, tolerance, metric)


def inspect_keys(
    image: np.ndarray, row: Record, model: AffineChart, keys: dict[str, Point]
) -> dict[str, Point]:
    ppm = row["size_px"][0] / row["frame_scale_m"]
    detected = {}
    for name, location in row["witness_pixels"]["keys_xyz"].items():
        point = centroid(image, location, 0.0232 * ppm, name.split("_")[0])
        estimated = simple_map(model, np.asarray([point]))[0]
        if any(abs(estimated[i] - keys[name][i]) > 12 for i in (0, 1)):
            raise ValueError(
                "Visible asymmetric hardware disagrees with its fitted seat."
            )
        detected[name] = point
    return detected


def read_liner(image: np.ndarray, row: Record, tol: int) -> Record:
    model = chart(image, row, CLIP, tol)
    role = row["stage_face"]
    keys = {
        f"{color}_{index}": (1000 * u, 1036)
        for color, values in LAYOUT["liner_mount_keys"][role].items()
        for index, u in enumerate(values)
    }
    keyed = inspect_keys(image, row, model, keys)
    ppm = row["size_px"][0] / row["frame_scale_m"]
    visual = [
        centroid(image, stamp, 0.022 * ppm, "tide")
        for stamp in row["witness_pixels"]["trace_xyz"]
    ]
    xys = [model.in_chart(point, 0.45) for point in visual]
    vx, vy = model.vector_in_chart(visual[0], visual[-1], 0.6)
    direction = div(pad(vy, 2.6), vx)
    slope1000 = band_record(mul(direction, band_value(1000)))
    ends = []
    for q, (x, y) in zip((-640, 640), (xys[0], xys[-1]), strict=True):
        # The pale material band has finite thickness and small chipped edges.
        band = add(y, mul(direction, sub(band_value(q), x)))
        ends.append(band_record(pad(band, 9.0)))
    return {
        "corners_px": model.anchors,
        "asymmetric_keys_px": keyed,
        "mineral_centers_px": visual,
        "chart_samples_mm": [box_record(obs) for obs in xys],
        "slope_thousandths": slope1000,
        "depth_endpoints_mm": ends,
    }


def ruler(
    image: np.ndarray,
    row: Record,
) -> tuple[Point, Point]:
    ppm = row["size_px"][0] / row["frame_scale_m"]
    return tuple(
        centroid(image, dot, 0.0108 * ppm, "ruler")
        for dot in row["witness_pixels"]["ruler_xyz"]
    )


def plan_keys() -> dict[str, Point]:
    return {
        f"{name}_{i}": (x * 1000, y * 1000)
        for name, points in LAYOUT["tray_keys"].items()
        for i, (x, y) in enumerate(points)
    }


def read_eyes(image: np.ndarray, row: Record, tol: int) -> Record:
    model = chart(image, row, PLAN, tol)
    keys = inspect_keys(image, row, model, plan_keys())
    ppm = row["size_px"][0] / row["frame_scale_m"]
    eye_px = {
        label: centroid(image, expected, 0.044 * ppm, "brass")
        for label, expected in row["witness_pixels"]["eye_xyz"].items()
    }
    scale = ruler(image, row)
    one_metre, _ = model.vector_in_chart(*scale, 1.0)
    if not one_metre[0] < 1000 < one_metre[1]:
        raise ValueError(
            "The photograph's keyed plan scale disagrees with the metre rule."
        )
    return {
        "eye_bores_px": eye_px,
        "eye_plan_bounds_mm": {
            k: box_record(model.in_chart(p, 0.8)) for k, p in eye_px.items()
        },
        "corners_px": model.anchors,
        "keys_px": keys,
        "scale_marks_px": scale,
        "one_metre_plan_check": band_record(one_metre),
    }


def read_heights(image: np.ndarray, row: Record, tol: int) -> Record:
    start, end = ruler(image, row)
    bottom = uncertainty(start[1], tol + 0.35)
    top = uncertainty(end[1], tol + 0.35)
    span = sub(bottom, top)
    measured = {}
    for name, point in row["witness_pixels"]["eye_xyz"].items():
        ppm = row["size_px"][0] / row["frame_scale_m"]
        tip = centroid(image, point, 0.043 * ppm, "brass")
        rail = sub(bottom, uncertainty(tip[1], tol + 0.55))
        height = mul(div(rail, span), band_value(1000))
        measured[name] = {
            "eye_side_center_px": tip,
            "band_mm": band_record(pad(height, 1.3)),
        }
    stand = row["witness_pixels"]["stand_zero_xyz"]
    if abs(start[1] - (stand[0][1] + stand[1][1]) / 2) > 2.5:
        raise ValueError("Rule zero is separated from the support top datum.")
    return {
        "scale_marks_px": [start, end],
        "zero_rail_px": stand,
        "measurements": measured,
    }


def patch_pixels(
    image: np.ndarray, model: AffineChart, corners: list[list[float]]
) -> np.ndarray:
    p, q = np.array(corners)
    center = (p + q) / 2
    radius = max(abs(p - q)) * 1.12 + 12
    patch, xx, yy = crop(image, tuple(center), radius)
    coords = np.c_[xx.ravel(), yy.ravel()]
    ct = simple_map(model, coords)
    corners_xy = simple_map(model, np.array(corners))
    lo, hi = corners_xy.min(axis=0), corners_xy.max(axis=0)
    relative = (ct - lo) / (hi - lo)
    # Pick material color inside the label boundary, away from its engraved letter.
    seed = np.all((relative > 0.13) & (relative < 0.86), axis=1) & (
        (relative[:, 0] < 0.34) | (relative[:, 0] > 0.67)
    )
    color = np.median(patch.reshape(-1, 3)[seed], axis=0)
    color_gap = np.linalg.norm(patch.reshape(-1, 3) - color, axis=1)
    read_area = np.all((relative >= -0.12) & (relative <= 1.12), axis=1)
    marked = coords[(color_gap < 17.0) & read_area]
    if len(marked) < 800:
        raise ValueError("Floor patch face is broken or unresolvable.")
    return marked


def read_tray(image: np.ndarray, row: Record, tol: int) -> Record:
    model = chart(image, row, PLAN, tol)
    keys = inspect_keys(image, row, model, plan_keys())
    patches = {}
    for letter, corners in row["witness_pixels"]["patch_xyz"].items():
        visible = patch_pixels(image, model, corners)
        est = simple_map(model, visible)
        indices = (
            int(est[:, 0].argmin()),
            int(est[:, 1].argmin()),
            int(est[:, 0].argmax()),
            int(est[:, 1].argmax()),
        )
        points = [tuple(visible[i]) for i in indices]
        bounds = []
        for px, axis in zip(points, (0, 1, 0, 1), strict=True):
            bounds.append(band_record(model.in_chart(px, 1.5)[axis]))
        patches[letter] = {"edge_witness_px": points, "bounds_mm": bounds}
    return {"corners_px": model.anchors, "keys_px": keys, "floor_patches": patches}


def read_packet(
    paths: dict[int, Path], findings: dict[int, Record], tolerance: int
) -> Record:
    originals = {role: decode(path) for role, path in paths.items()}
    front = read_liner(originals[1], findings[1], tolerance)
    side = read_liner(originals[2], findings[2], tolerance)
    eyes = read_eyes(originals[3], findings[3], tolerance)
    tray = read_tray(originals[4], findings[4], tolerance)
    heights = read_heights(originals[5], findings[5], tolerance)
    return {
        "pixel_uncertainty": tolerance,
        "front": front,
        "side": side,
        "installed_hangers": eyes,
        "floor_tray": tray,
        "heights": heights,
        "eye_bands": {
            label: [
                *eyes["eye_plan_bounds_mm"][label],
                heights["measurements"][label]["band_mm"],
            ]
            for label in OPTIONS
        },
        "patch_bands": {
            label: tray["floor_patches"][label]["bounds_mm"] for label in OPTIONS
        },
    }
