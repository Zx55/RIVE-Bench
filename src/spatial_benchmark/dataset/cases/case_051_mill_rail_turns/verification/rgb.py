"""Measure the six source crops directly from rubric-visible RGB marks."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

ORDER = "ABCD"
CANONICAL = (0, 180, -90, 90)


def array(path: Path, rotate: int = 0) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB").rotate(rotate), dtype=np.int16)


def blocks(mask: np.ndarray, minimum: int = 1) -> list[np.ndarray]:
    hits = np.flatnonzero(mask)
    return [
        v
        for v in np.split(hits, np.where(np.diff(hits) > 1)[0] + 1)
        if len(v) >= minimum
    ]


def measure_bench(path: Path, role: int) -> Record:
    photo = array(path)
    hue = photo[405:419].mean(axis=0)
    r, g, b = hue.T
    marks = (r > 168) & (g > 169) & (b > 156) & (r - g < 20) & (g - b < 24)
    # Avoid the two ends of the physical rule where beige board may show.
    marks[:40] = False
    marks[1510:] = False
    areas = blocks(marks)
    active = [float(v.mean() + 0.5) for v in areas if len(v) <= 5]
    if not active:
        raise ValueError(
            "Bench metric ticks are not visible in the prescribed measurement strip."
        )
    breaks = np.diff(active)
    standard = float(np.median(breaks))
    if not 80 < standard < 100 or np.max(np.abs(breaks - standard)) > 3:
        raise ValueError(
            f"Bench metric tick spacing is irregular in photograph {role}: {active}."
        )
    base_hint = 1225 if role == 1 else 271
    zero = min(active, key=lambda x: abs(x - base_hint))
    if abs(zero - base_hint) > 7:
        raise ValueError("No ruler tick registers the visible center witness stripe.")
    measures = [round((x - zero) / standard) / 5 for x in active]
    k, o = np.polyfit(measures, active, 1)
    if max(abs(o + k * x - p) for x, p in zip(measures, active, strict=True)) > 0.80:
        raise ValueError("The fixed rail scale does not have a consistent pitch.")

    limits = (140, 465) if role == 1 else (1020, 1398)
    x0, x1 = limits
    cap = photo[334:346, x0:x1]
    r, g, b = cap.transpose(2, 0, 1)
    gold = (r > 227) & (g > 203) & (r - g > 12) & (g - b > 23)
    support = np.flatnonzero(gold.sum(axis=0) >= 5) + x0
    if len(support) < 6:
        raise ValueError(
            f"The rail cap is not visibly separated from the bench in photograph {role}."
        )
    endpoint = float(support.min() if role == 1 else support.max() + 1)
    span = abs((endpoint - o) / k)
    body_roi = (510, 570) if role == 1 else (870, 990)
    cut = photo[326:356, body_roi[0] : body_roi[1]]
    r, g, b = cut.transpose(2, 0, 1)
    body = (r - g > 48) & (g - b > 7) & (r > 174)
    rows = np.flatnonzero(body.sum(axis=1) >= 0.7 * body.shape[1])
    if not 10 <= len(rows) <= 16:
        raise ValueError("The independent rail silhouette width is missing.")
    halfwidth = len(rows) / (2 * k)
    return {
        "cap_native_x": endpoint,
        "ruler_zero_x": float(o),
        "unit_pixel_pitch": float(k),
        "ruler_marks_px": active,
        "end_span_m": float(span),
        "halfwidth_m": float(halfwidth),
        "rail_silhouette_pixels": len(rows),
    }


def edges(mask: np.ndarray, marker: int) -> tuple[float, float]:
    mask = mask.copy()
    for gap in blocks(~mask):
        if len(gap) <= 5 and gap[0] > 0 and gap[-1] < len(mask) - 1:
            mask[gap] = True
    proposals = [row for row in blocks(mask, 12) if row[0] <= marker <= row[-1]]
    if len(proposals) != 1:
        raise ValueError(
            f"Expected a retained colored lane cross-section at {marker}, got {[(v[0], v[-1]) for v in blocks(mask, 12)]}."
        )
    run = proposals[0]
    return float(run[0]), float(run[-1] + 1)


def measure_lane(path: Path, role: int) -> Record:
    photo = array(path, CANONICAL[role - 3])
    r, g, b = photo.transpose(2, 0, 1)
    cap = (r - g > 56) & (r - b > 75)
    # This window encloses only the physical standard and its two red end pegs.
    y0, y1, x0, x1 = 806, 837, 128, 420
    dots = cap[y0:y1, x0:x1]
    regions = blocks(dots.sum(axis=0) >= 3, 4)
    if len(regions) != 2:
        raise ValueError(
            f"The independent two-meter standard lacks both cap centers in {role}."
        )
    rulers = [float(v.mean() + x0 + 0.5) for v in regions]
    pitch = (rulers[1] - rulers[0]) / 2
    if not 126 < pitch < 136:
        raise ValueError("Two-meter scale differs from its visible dimensions.")

    floor = (g - r > 8) & (g - b > 2)
    ys, ye = edges(floor[:, 195:207].sum(axis=1) >= 9, 320)
    xs, xe = edges(floor[1084:1096].sum(axis=0) >= 9, 943)
    a, b = (xe - xs) / pitch, (ye - ys) / pitch
    middle_y = round((ys + ye) / 2)
    middle_x = round((xs + xe) / 2)
    start_x, _ = edges(floor[middle_y - 3 : middle_y + 4].sum(axis=0) >= 5, 480)
    _, end_y = edges(floor[:, middle_x - 3 : middle_x + 4].sum(axis=1) >= 5, 780)
    m = min(xs - start_x, end_y - ye) / pitch
    diag = []
    xL = max(0, round(xs - 2.1 * pitch))
    xR = round(xe)
    for y in range(round(ye) + 5, round(ye + 2.0 * pitch)):
        p, _ = edges(floor[y, xL:xR], round((xs + xe) / 2) - xL)
        p += xL
        if p < xs - 5:
            diag.append([y + 0.5, p])
    if len(diag) >= 16:
        slope, offset = np.polyfit([z[0] for z in diag], [z[1] for z in diag], 1)
        if not 0.91 < slope < 1.09:
            raise ValueError(
                "The visible corner bevel is inconsistent with the straight cut model."
            )
        cx = (xs - ye * slope - offset) / pitch
        cy = ((xs - offset) / slope - ye) / pitch
        bevel = [float(cx), float(cy)]
    elif diag:
        raise ValueError(
            "The surviving nose is visually ambiguous between square and clipped."
        )
    else:
        bevel = [0.0, 0.0]
    return {
        "letter": ORDER[role - 3],
        "widths_m": [a, b],
        "clip_intercepts_m": bevel,
        "arm_m": m,
        "native_scale_centers_x": rulers,
        "unit_pixel_pitch": pitch,
        "color_edges_px": [xs, xe, ys, ye],
        "end_edges_px": [start_x, end_y],
        "diagonal_sample_px": diag,
    }


def read_packet(paths: dict[int, Path]) -> Record:
    ends = [measure_bench(paths[i], i) for i in (1, 2)]
    lanes = {key: measure_lane(paths[i], i) for i, key in enumerate(ORDER, 3)}
    return {
        "bench_views": ends,
        "axis_m": sum(row["end_span_m"] for row in ends),
        "radius_m": float(np.mean([row["halfwidth_m"] for row in ends])),
        "lanes": lanes,
        "scope": "Metric colors, floor edges and straight spans parsed from the native RGB images.",
    }
