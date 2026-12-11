"""Decode both registered grilles, their signed mount keys and ring centers."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_058_transom_grilles.geometry import (
    ORDER,
    swap_rows,
    survey_rear,
)
from spatial_benchmark.dataset.cases.case_058_transom_grilles.layout import BAYS
from spatial_benchmark.dataset.cases.case_058_transom_grilles.paths import path


def rgb(p: Path) -> np.ndarray:
    with Image.open(p) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def bounds(mask: np.ndarray, center: int) -> list[int]:
    ids = np.flatnonzero(mask)
    runs = [
        x
        for x in np.split(ids, np.where(np.diff(ids) > 1)[0] + 1)
        if len(x) and x[0] <= center <= x[-1]
    ]
    if len(runs) != 1:
        raise ValueError("The visible aperture does not contain its measured center.")
    return [int(runs[0][0]), int(runs[0][-1]) + 1]


def centroid(m: np.ndarray) -> tuple[float, float]:
    v, u = np.where(m)
    if len(u) < 3:
        raise ValueError("The registered witness is missing.")
    return float(u.mean() + 0.5), float(v.mean() + 0.5)


def marks(p: np.ndarray, row: bool) -> tuple[float, float, list[float]]:
    selected = []
    for j in (*range(6), *range(6, 12)):
        a, b = (186 + 106 * j, 219) if row else (174, 230 + 106 * j)
        x, y = a - 5, b - 5
        sample = p[y : y + 11, x : x + 11]
        light = sample.min(axis=2) > 190
        u, v = centroid(light)
        selected.append(float(x + u if row else y + v))
    scale, origin = np.polyfit(list(range(12)), selected, 1)
    if (
        not 104 < scale < 108
        or np.max(np.abs(np.array(selected) - (origin + scale * np.arange(12)))) > 1.2
    ):
        raise ValueError(
            f"The actual plate trim does not support a common chart: {selected}."
        )
    return float(origin), float(scale), selected


def plate(p: np.ndarray, *, repeated: bool = False) -> Record:
    x0, kx, mx = marks(p, True)
    y0, ky, my = marks(p, False)
    mask = (p[:, :, 1] > 199) & (p[:, :, 2] > 184)
    surveys = {}
    observed_r = []
    observed_l = []
    corner_clear_max = 0
    bays = BAYS | (
        {"repeat_left": (0, 12), "repeat_right": (6, 12)} if repeated else {}
    )
    for name, (a, b) in bays.items():
        cells = []
        for j in range(5):
            for i in range(5):
                u = round(x0 + kx * (a + i + 0.5))
                v = round(y0 + ky * (b + j + 0.5))
                light = int(np.count_nonzero(mask[v - 5 : v + 6, u - 5 : u + 6]))
                if 4 < light < 117:
                    raise ValueError("A photographed aperture core is partly blocked.")
                if light >= 117:
                    cells.append((i, j))
                    cut = round(v + ky * 0.333)
                    lo, hi = bounds(mask[cut, u - 45 : u + 46], 45)
                    observed_r.append((hi - lo) / (2 * kx))
        present = set(cells)
        for j in range(1, 5):
            for i in range(1, 5):
                u = round(x0 + kx * (a + i))
                v = round(y0 + ky * (b + j))
                count = int(mask[v - 5 : v + 6, u - 5 : u + 6].sum())
                corner_clear_max = max(corner_clear_max, count)
        if corner_clear_max > 4:
            raise ValueError("A photographed corner lacks its solid diagonal guard.")
        for j in range(5):
            for i in range(5):
                u = round(x0 + kx * (a + i + 0.5))
                v = round(y0 + ky * (b + j + 0.5))
                for di, dj in ((1, 0), (0, 1)):
                    if i + di >= 5 or j + dj >= 5:
                        continue
                    X, Y = round(u + kx * di / 2), round(v + ky * dj / 2)
                    light = int(mask[Y - 3 : Y + 4, X - 3 : X + 4].sum()) > 42
                    expected = (i, j) in present and (i + di, j + dj) in present
                    if light != expected:
                        raise ValueError(
                            "A documented positive bridge or blocked seam disagrees with the RGB."
                        )
                    if light:
                        cut = (
                            mask[Y - 43 : Y + 44, X] if di else mask[Y, X - 43 : X + 44]
                        )
                        lo, hi = bounds(cut, 43)
                        observed_l.append((hi - lo) / (2 * (ky if di else kx)))
        surveys[name] = [list(q) for q in sorted(cells)]
    if repeated and (
        surveys.pop("repeat_left") != surveys["A"]
        or surveys.pop("repeat_right") != surveys["B"]
    ):
        raise ValueError(
            "The independently visible outer rows have different aperture geometry."
        )
    return {
        "cells": surveys,
        "chart_origin_px": [x0, y0],
        "pitches_px": [kx, ky],
        "trim_marks_px": [mx, my],
        "core_range": [min(observed_r), max(observed_r)],
        "bridge_range": [min(observed_l), max(observed_l)],
        "corner_clear_pixels_max": corner_clear_max,
        "repeated_row_verified": repeated,
    }


def low_key(p: np.ndarray, x: int, y: int) -> bool:
    patch = p[y - 5 : y + 6, x - 5 : x + 6]
    ring = p[y - 18 : y + 19, x - 18 : x + 19]
    jj, ii = np.mgrid[-18:19, -18:19]
    circle = (ii**2 + jj**2 >= 11**2) & (ii**2 + jj**2 <= 17**2)
    warm = (ring[:, :, 0] > ring[:, :, 2] + 24) & (ring[:, :, 0] > 125)
    return bool(np.median(patch[:, :, 1]) < 115 and int((circle & warm).sum()) >= 12)


def physical_key_centers(p: np.ndarray, xy: list[tuple[int, int]]) -> list[list[float]]:
    values = []
    for x, y in xy:
        s = p[y - 12 : y + 13, x - 12 : x + 13]
        dark = s[:, :, 1] < 117
        u, v = centroid(dark)
        values.append([x - 12 + u, y - 12 + v])
    return values


def seat(p: np.ndarray, loose: np.ndarray) -> Record:
    left = [(round(153 + 112 * x), 357) for x in (-1.04, -0.60)]
    right = [(round(153 + 112 * x), 357) for x in (11.60, 12.04)]
    on_left = all(low_key(p, *a) for a in left)
    r = all(low_key(p, *a) for a in right)
    if on_left == r:
        raise ValueError("Both seated key holes must identify exactly one x side.")
    header = physical_key_centers(p, right if r else left)
    old = []
    for x in (211, 258):
        y = 121
        crop = loose[y - 12 : y + 13, x - 12 : x + 13]
        u, v = centroid(crop.min(axis=2) > 201)
        old.append([x - 12 + u, y - 12 + v])
    # Common frame stops are the pale vertical shared faces at both ends.
    s = p[320:452].min(axis=2)
    bright = (s > 195).sum(axis=0) > 107
    xlo = [int(q) for q in np.flatnonzero(bright) if 88 < q < 122]
    xhi = [int(q) for q in np.flatnonzero(bright) if 1411 < q < 1451]
    if min(len(xlo), len(xhi)) < 11:
        raise ValueError("The mounted common left or right stop is not exposed.")
    # The actual higher tongue is visible in its socket and never carries the facing bit.
    patch = p[290:318, 746:792]
    up = int(np.count_nonzero(patch.min(axis=2) > 193))
    if up < 750:
        raise ValueError("The physical upper locating tongue is missing.")
    a, b = (max(xlo) + 1, min(xhi))
    center = (a + b) / 2
    delta = [
        (float(np.mean([u for u, v in old])) - (186 + 5.5 * 106)) / 106,
        (float(np.mean([u for u, v in header])) - center) / 112,
    ]
    return {
        "reflect": r,
        "mounted_paired_holes_px": header,
        "loose_paired_holes_px": old,
        "stop_inner_edges_px": [a, b],
        "upper_tongue_bright_pixels": up,
        "signed_keys_grid": delta,
    }


def read_detent(p: np.ndarray) -> Record:
    centers = ((410, 240), (410, 840))
    intervals = []
    for x, y in centers:
        scores = [
            float(p[y + dy - 5 : y + dy + 6, x + dx - 5 : x + dx + 6, 0].mean())
            for dx in (-3, 0, 3)
            for dy in (-3, 0, 3)
        ]
        intervals.append([min(scores), max(scores)])
    upper, lower = intervals
    margin = max(upper[0] - lower[1], lower[0] - upper[1])
    if margin < 26:
        raise ValueError(f"Installed row locking pin remains ambiguous: {intervals}")
    return {
        "lower": lower[0] > upper[1],
        "red_mean_intervals": intervals,
        "contrast_margin": margin,
        "centers_px": [list(center) for center in centers],
    }


def target(p: np.ndarray, role: int) -> Record:
    shape = p.min(axis=2)
    r, g, b = p.transpose(2, 0, 1)
    color = (r - g > 25) & (r - b > 42) & (r > 211)
    comp, _, stats, points = cv2.connectedComponentsWithStats(
        color.astype(np.uint8), connectivity=8
    )
    candidates = []
    for i in range(1, comp):
        x, y, w, h, area = map(int, stats[i])
        if 28 <= w <= 45 and 28 <= h <= 45 and 190 <= area <= 800:
            px, py = points[i]
            candidates.append((float(px + 0.5), float(py + 0.5)))
    survey = {}
    for j, name in enumerate("AB" if role == 4 else "CD"):
        origin = 168 + 6 * j * 109
        corners = []
        for u, v in ((-0.08, 0), (5.08, 0), (-0.08, 5), (5.08, 5)):
            a, b = round(origin + 109 * u), round(112 + 109 * v)
            patch = shape[b - 7 : b + 8, a - 7 : a + 8] > 213
            x, y = centroid(patch)
            corners.append([a - 7 + x, b - 7 + y])
        kx = ((corners[1][0] + corners[3][0]) - (corners[0][0] + corners[2][0])) / (
            2 * 5.16
        )
        ky = ((corners[2][1] + corners[3][1]) - (corners[0][1] + corners[1][1])) / 10
        x0 = (corners[0][0] + corners[2][0]) / 2 + 0.08 * kx
        y0 = (corners[0][1] + corners[1][1]) / 2
        matching = [
            (x, y)
            for x, y in candidates
            if x0 < x < x0 + 5 * kx and y0 < y < y0 + 5 * ky
        ]
        if len(matching) != 2 or not 106 < kx < 112 or not 106 < ky < 112:
            raise ValueError(
                f"The front strip does not carry two aligned rings in bay {name}: {matching}."
            )
        cells = []
        errors = []
        for u, v in matching:
            x, y = (u - x0) / kx - 0.5, (v - y0) / ky - 0.5
            cells.append([round(x), round(y)])
            errors.append(max(abs(x - round(x)), abs(y - round(y))))
        if max(errors) > 0.046:
            raise ValueError(
                "A real ring center moves outside the readable projected core."
            )
        survey[name] = {
            "cells": sorted(cells),
            "native_centers": [list(p) for p in matching],
            "max_center_error_cells": max(errors),
            "corners_px": corners,
        }
    return survey


def read_packet(paths: dict[int, Path]) -> Record:
    images = {i: rgb(p) for i, p in paths.items()}
    front = plate(images[1])
    rear = plate(images[2], repeated=True)
    mount = seat(images[3], images[2])
    detent = read_detent(images[6])
    markers = target(images[4], 4) | target(images[5], 5)
    a = {k: set(map(tuple, v)) for k, v in front["cells"].items()}
    b = {k: set(map(tuple, v)) for k, v in rear["cells"].items()}
    installed = survey_rear(b) if mount["reflect"] else b
    if detent["lower"]:
        installed = swap_rows(installed)
    paths = {}
    reachable = {}
    for k in ORDER:
        u, v = map(tuple, markers[k]["cells"])
        both = a[k] & installed[k]
        if u not in both or v not in both:
            raise ValueError(
                "A physical ring no longer reads as the center of an open core."
            )
        paths[k] = [list(i) for i in path(both, u, v)]
        reachable[k] = [list(i) for i in sorted(both) if path(both, u, i)]
    return {
        "front": front,
        "rear": rear,
        "mounted": mount,
        "detent": detent,
        "rings": markers,
        "answer": "".join(k for k in ORDER if paths[k]),
        "path_witnesses": paths,
        "reachable": reachable,
    }
