"""Measure registered fragment marks, seat profiles and painted bands from RGB."""

from fractions import Fraction
from itertools import product
from math import ceil, floor, hypot
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_061_ceramic_sign_refit.geometry import (
    LAYOUT,
    OPTIONS,
    PARTS,
    Record,
)

SCALE = 1000


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as raw:
        return np.asarray(raw.convert("RGB"), dtype=np.int16)


def index_runs(values: np.ndarray) -> list[tuple[int, int]]:
    shifted = np.flatnonzero(np.diff(np.r_[False, values, False]))
    return [(int(a), int(b)) for a, b in zip(shifted[::2], shifted[1::2], strict=True)]


def clips(center: float, radius: float, total: int) -> np.ndarray:
    return np.arange(
        max(1, floor(center - radius)), min(total - 1, ceil(center + radius) + 1)
    )


def anchor(
    arr: np.ndarray, near: float, path: np.ndarray, axis: int, search: float
) -> float:
    i = clips(near, search, arr.shape[axis])
    if axis == 0:
        before = arr[i[:, None] - 1, path]
        after = arr[i[:, None], path]
    else:
        before = arr[path, i[:, None] - 1]
        after = arr[path, i[:, None]]
    strength = np.linalg.norm(np.median(after - before, axis=1), axis=1)
    k = max(range(len(i)), key=lambda a: (strength[a], -abs(i[a] - near)))
    if strength[k] < 12 or abs(i[k] - near) > search + 0.8:
        raise ValueError(
            f"Unresolved ceramic edge at {near:.1f}. Measured {i[k]} and contrast {strength[k]:.1f}."
        )
    return float(i[k])


def frame_anchors(arr: np.ndarray, item: Record, resized: bool) -> Record:
    points = item["outline_xyz"]
    u, v = sorted((points[0][0], points[1][0]))
    t, b = sorted((points[0][1], points[2][1]))
    height, width = arr.shape[:2]
    scan_x = clips(u + 0.131 * (v - u), min(0.04 * (v - u), 14), width)
    scan_y = clips(b - 0.064 * (b - t), min(0.013 * (b - t), 8), height)
    r = 1.4 if resized else 2.4
    top, bottom = (anchor(arr, q, scan_x, 0, r) for q in (t, b))
    # X edges are necessary for piece landmark registration. The fixed ends
    # instead use their projected physical seam columns to enter a paint stub.
    left, right = (anchor(arr, q, scan_y, 1, r) for q in (u, v))
    return {"top": top, "bottom": bottom, "left": left, "right": right}


def normalize_y(frame: Record, y: float) -> float:
    return LAYOUT["height"] * (frame["bottom"] - y) / (frame["bottom"] - frame["top"])


def normalize_x(frame: Record, x: float, width: float, rear: bool) -> float:
    left, right = frame["left"], frame["right"]
    return width * ((right - x) if rear else (x - left)) / (right - left)


def mark_read(arr: np.ndarray, item: Record, frame: Record, resized: bool) -> Record:
    observations = {}
    w, rear = item["place"][3:5]
    scale = (frame["right"] - frame["left"]) / w
    for shape, data in item["through_holes"].items():
        x, y = data["xyz"]
        dx = data["radius_mm"] * scale
        w0 = dx + (2 if resized else 4)
        ux = clips(x, w0, arr.shape[1])
        vy = clips(y, w0, arr.shape[0])
        area = arr[vy[:, None], ux]
        rows, cols = np.nonzero(area.max(axis=-1) < 118)
        if len(rows) < (8 if resized else 35):
            raise ValueError(
                f"No visible {shape} through-hole with a dark core at {(x, y)}."
            )
        x0, x1 = ux[cols].min(), ux[cols].max() + 1
        y0, y1 = vy[rows].min(), vy[rows].max() + 1
        found = (float(x0 + x1) / 2, float(y0 + y1) / 2)
        if (x1 - x0) * 0.61 > y1 - y0 or hypot(found[0] - x, found[1] - y) > 2.6:
            raise ValueError(
                f"Unresolved {shape} mouth centered at {found} for {(x, y)}."
            )
        observations[shape] = {
            "box_px": [int(x0), int(y0), int(x1), int(y1)],
            "xy_mm": [
                round(normalize_x(frame, found[0], w, rear), 4),
                round(normalize_y(frame, found[1]), 4),
            ],
        }
    a, b = observations["square"]["xy_mm"], observations["round"]["xy_mm"]
    diff = [compare2 - compare1 for compare1, compare2 in zip(a, b, strict=True)]
    nom = LAYOUT["common_key"]
    ranks = sorted(
        (hypot((p[0] - nom[0]) - diff[0], (p[1] - nom[1]) - diff[1]), name)
        for name, p in LAYOUT["id_round_hole"].items()
    )
    limit = 4.2 if resized else 3.2
    if ranks[0][0] > limit or ranks[1][0] - ranks[0][0] < 2 * limit:
        raise ValueError(f"Ambiguous through-hole identity at {ranks}.")
    # Recover the actual top notch from the dark holder inside its mouth.
    notch = item["notch_xyz"]
    cx = sum(p[0] for p in notch) / len(notch)
    cy = frame["top"] + (frame["bottom"] - frame["top"]) * 0.016
    ix = clips(cx, 0.7 if resized else 1.7, arr.shape[1])
    iy = clips(cy, 0.7 if resized else 1.7, arr.shape[0])
    sample = np.median(arr[iy[:, None], ix], axis=(0, 1))
    if sample[0] > 122 or sample[0] > sample[1] + 5 or abs(a[0] - 33) > limit:
        raise ValueError("The signed square-bore and dark top notch are ambiguous.")
    notch_x = normalize_x(frame, cx, w, rear)
    if not 91 <= notch_x <= 100:
        raise ValueError("The notch lies on the wrong side of the body frame.")
    return {
        "holes": observations,
        "delta_xy_mm": [round(d, 4) for d in diff],
        "id": ranks[0][1],
        "other_id_clearance_mm": round(ranks[1][0] - ranks[0][0], 4),
        "signed_top_notch_x_mm": round(notch_x, 4),
        "rear": rear,
    }


def seat_read(
    arr: np.ndarray, item: Record, frame: Record, role: int, resized: bool
) -> Record:
    result = {}
    for side in ("lip", "recess"):
        candidates = [s for s in item["slots"] if s["side"] == side]
        if not candidates:
            continue
        x = candidates[0]["target_xyz"][0][0]
        x_ticks = clips(x, 0.7 if resized else 1.4, arr.shape[1])
        low = ceil(frame["top"] + (frame["bottom"] - frame["top"]) * 0.063)
        high = floor(frame["bottom"] - (frame["bottom"] - frame["top"]) * 0.06)
        column = np.median(arr[low:high, x_ticks], axis=1)
        red, green, blue = column.T
        clay = (red >= 108) & (red - green >= 17) & (green - blue >= 12)
        selected = clay if side == "lip" else ~clay
        runs = index_runs(selected)
        stations = []
        widths = []
        for a, b in runs:
            lo, hi = (normalize_y(frame, low + i) for i in (b, a))
            if hi - lo < 4.5:
                continue
            center = (lo + hi) / 2
            allowed = LAYOUT["slot_stations"]
            k = min(range(len(allowed)), key=lambda j: abs(allowed[j] - center))
            nominal_width = LAYOUT[
                "tongue_width" if side == "lip" else "slot_clear_width"
            ]
            if abs(allowed[k] - center) > 4.5 or abs(hi - lo - nominal_width) > (
                4.7 if resized else 3.6
            ):
                raise ValueError(
                    f"Unexpected {side} traces in {role}: center {center:.2f}, width {hi - lo:.2f}."
                )
            stations.append(k)
            widths.append(round(hi - lo, 4))
        if len(stations) != 2:
            raise ValueError(f"Unexpected {side} station count in {role}: {stations}.")
        rgb = []
        for sl in candidates:
            u, v = sl["target_xyz"][0]
            ux = clips(u, 0.45 if resized else 1.25, arr.shape[1])
            vy = clips(v, 0.45 if resized else 1.25, arr.shape[0])
            rgb.append([int(p) for p in np.median(arr[vy[:, None], ux], axis=(0, 1))])
        if side == "recess":
            for k, (r, g, _) in enumerate(rgb):
                if (k in stations) != (r >= 150 and r - g < 15):
                    raise ValueError(
                        f"The {side} at station {k} lacks its light lower shelf."
                    )
        result[side] = {
            "mask": sum(1 << j for j in stations),
            "stations": sorted(stations),
            "width_mm": widths,
            "mid_ray_rgb": rgb,
        }
    return result


def bound_endpoint(
    frame: Record, row: float, radius: float, resized: bool
) -> list[int]:
    anchor_radius = 0.75 if resized else 0.95
    span = []
    for p, q in product((-anchor_radius, anchor_radius), repeat=2):
        r = frame | {"top": frame["top"] + p, "bottom": frame["bottom"] + q}
        span.extend(normalize_y(r, y) for y in (row - radius, row + radius))
    # With a flat-tangent continuation the first 6 mm differ from the seam by
    # at most 0.2 mm, even at maximal curve excursion.
    return [floor((min(span) - 0.22) * SCALE), ceil((max(span) + 0.22) * SCALE)]


def stripe_read(
    arr: np.ndarray, item: Record, frame: Record, radius: float, resized: bool
) -> Record:
    result = {}
    sides = (
        ("left", "right") if len(item["paint"]["A"]) == 2 else tuple(item["paint"]["A"])
    )
    for side in sides:
        sample = item["paint"]["A"][side]["sample_xyz"][1][0]
        ticks = clips(sample, 0.36 if resized else 1.10, arr.shape[1])
        a = floor(frame["top"] + 5)
        b = ceil(frame["bottom"] - 5)
        color = np.median(arr[a:b, ticks], axis=1)
        red, green, blue = color.T
        painted = (green - red >= 21) & (blue - red >= 12) & (red < 133)
        runs = [(lo + a, hi + a) for lo, hi in index_runs(painted) if hi - lo >= 2]
        if len(runs) != 4:
            raise ValueError(
                f"Expected four visible stripe runs at {side} [{sample:.2f}]: {runs}"
            )
        for letter, (lo, hi) in zip(OPTIONS, reversed(runs), strict=True):
            code = item["paint"][letter][side]
            span_mm = [-LAYOUT["stripe_halfwidth"], LAYOUT["stripe_halfwidth"]]
            true_span = [
                round((code["nominal_edge_center_mm"] + q) * SCALE) for q in span_mm
            ]
            ends = [bound_endpoint(frame, y, radius, resized) for y in (hi, lo)]
            if any(not r[0] <= x <= r[1] for r, x in zip(ends, true_span, strict=True)):
                raise ValueError(
                    f"Stripe read {ends} misses nominal {true_span} at {(letter, side)}."
                )
            result.setdefault(letter, {})[side] = {
                "bounds": ends,
                "chart_y_px": [lo, hi],
                "roi_cols_px": [int(z) for z in ticks],
                "visible_width_mm": round(
                    normalize_y(frame, lo) - normalize_y(frame, hi), 4
                ),
            }
    return result


def projected(value: Record | list, factor: Fraction, field: str = "") -> Record | list:
    if isinstance(value, dict):
        return {
            name: projected(v, factor, name) if isinstance(v, (dict, list)) else v
            for name, v in value.items()
        }
    keys = (
        "xyz",
        "outline_xyz",
        "notch_xyz",
        "target_xyz",
        "measurement_xyz",
        "back_edge_ref_xyz",
        "sample_xyz",
    )
    if (
        field in keys
        and len(value) == 2
        and all(type(p) in (float, int) for p in value)
    ):
        return [float(v * factor) for v in value]
    return [
        projected(v, factor, field) if isinstance(v, (dict, list)) else v for v in value
    ]


def read_packet(
    images: dict[int, Path],
    report: dict[int, Record],
    tolerance: float,
    resized: bool = False,
) -> Record:
    result = {}
    for role, path in sorted(images.items()):
        arr = read_rgb(path)
        info = report[role]
        shapes = info["witness_pixels"]
        factor = Fraction(arr.shape[1], info["size_px"][0])
        if resized:
            shapes = projected(shapes, factor)
        captures = {}
        for key, body in shapes.items():
            anchors = frame_anchors(arr, body, resized)
            item = {"frame": anchors}
            if key in PARTS:
                item["mark"] = mark_read(arr, body, anchors, resized)
                if item["mark"]["id"] != key:
                    raise ValueError(f"Signed key match failed for {key}.")
            if role <= 3:
                item["seats"] = seat_read(arr, body, anchors, role, resized)
            else:
                item["paint"] = stripe_read(arr, body, anchors, tolerance, resized)
            captures[key] = item
        result[str(role)] = captures
    return result
