"""Read the native lid shapes, calibrated probe strokes, and support centers."""

from itertools import product
from math import atan2
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.layout import GROUPS


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as picture:
        return np.asarray(picture.convert("RGB"), dtype=np.int16)


def runs(which: np.ndarray, minimum: int = 1) -> list[np.ndarray]:
    active = np.flatnonzero(which)
    return [
        r
        for r in np.split(active, np.where(np.diff(active) > 1)[0] + 1)
        if len(r) >= minimum
    ]


def span(which: np.ndarray, inside: int) -> tuple[float, float]:
    values = [r for r in runs(which, 14) if r[0] <= inside <= r[-1]]
    if len(values) != 1:
        raise ValueError(
            f"The measured full outline is not continuous around {inside}."
        )
    return float(values[0][0]), float(values[0][-1] + 1)


def color_parts(mask: np.ndarray, lower: int, upper: int) -> list[Record]:
    n, _, stats, center = cv2.connectedComponentsWithStats(
        mask.astype(np.uint8), connectivity=8
    )
    hits = []
    for i in range(1, n):
        u, v, w, h, size = map(int, stats[i])
        if lower <= size <= upper:
            hits.append(
                {
                    "bbox": [u, v, u + w, v + h],
                    "xy": (center[i] + 0.5).tolist(),
                    "count": size,
                }
            )
    return hits


def pegs(
    photo: np.ndarray, box: tuple[int, int, int, int]
) -> tuple[list[float], float]:
    a, b, c, d = box
    r, g, b_ = photo[b:d, a:c].transpose(2, 0, 1)
    tint = (r - g > 47) & (r - b_ > 68) & (r > 185)
    parts = sorted(color_parts(tint, 25, 255), key=lambda p: p["xy"][0])
    if len(parts) != 2:
        raise ValueError(
            f"The independent bar does not expose exactly two red survey pegs: {parts}."
        )
    x = [float(row["xy"][0]) + a for row in parts]
    return x, (x[1] - x[0]) / 5


def read_plan(photo: np.ndarray, reverse: bool) -> Record:
    marks, k = pegs(photo, (650, 1355, 1264, 1410))
    r, g, b = photo.transpose(2, 0, 1)
    wood = (r - g > 12) & (g - b > 13)
    u, U = span(wood[1183:1193].sum(axis=0) >= 8, 998)
    v, V = span(wood[:, 799:810].sum(axis=1) >= 8, 920)
    jade = (g - r > 45) & (g - b > 10)
    amber = (r - g > 46) & (g - b > 13)
    # Omit wood support background and the screws from the edge extraction.
    x, X = (
        span(jade[841:854].sum(axis=0) >= 10, 385)
        if not reverse
        else span(jade[439:454].sum(axis=0) >= 11, 454)
    )
    # Single uninterrupted jade run to the left of the notch in the base
    # and to its right in the alternate.
    jcol = (301, 318) if not reverse else (716, 730)
    # Use distinctive uninterrupted strips at x=310 and x=758 in the
    # registered aperture chart.
    if reverse:
        jcol = (712, 730)
    y, Y = span(jade[:, jcol[0] : jcol[1]].sum(axis=1) >= jcol[1] - jcol[0] - 3, 560)
    # Fit each of the two inside ledges separately, away from the screw.
    if not reverse:
        _, rel_x = span(jade[390:404].sum(axis=0) >= 10, 340)
        rel_y, _ = span(jade[:, 634:647].sum(axis=1) >= 10, 966)
        parts = [rel_x, X, y, rel_y]
    else:
        rel_x, _ = span(jade[961:976].sum(axis=0) >= 10, 672)
        _, rel_y = span(jade[:, 312:326].sum(axis=1) >= 10, 504)
        parts = [x, rel_x, rel_y, Y]

    a, A = span(amber[339:352].sum(axis=0) >= 10, 1010)
    b, B = span(amber[:, 1263:1279].sum(axis=1) >= 12, 460)

    def local(e: list[float]) -> list[float]:
        x0, x1, y0, y1 = e
        return [(x0 - u) / k, (x1 - u) / k, (V - y1) / k, (V - y0) / k]

    return {
        "body": [(U - u) / k, (V - v) / k],
        "jade_outer": local([x, X, y, Y]),
        "jade_inset": local(parts),
        "amber_pocket": local([a, A, b, B]),
        "meter_pegs_px": marks,
        "pitch_px_per_unit": k,
        "body_px": [u, U, v, V],
        "jade_px": [x, X, y, Y],
        "inset_px": parts,
        "amber_px": [a, A, b, B],
    }


def read_probe(photo: np.ndarray, role: int, shallow: bool) -> Record:
    center = 558 if role == 2 else 688
    if shallow:
        rows = [(1, 523), (2, 391), (3, 259), (4, 127)]
    elif role == 2:
        rows = [(4, 542), (5, 410), (6, 278)]
    else:
        rows = [(3, 589), (4, 457), (5, 325), (6, 193)]
    # These row annotations indicate the long ticks at the printed centimeter labels.
    # A read must find a strong real line at every selected window.
    ruler = photo[:, center - 10 : center - 4].mean(axis=(1, 2))
    seen = []
    for label, hint in rows:
        a, b = hint - 6, hint + 7
        readings = ruler[a:b]
        baseline = float(np.percentile(readings, 78))
        contrast = baseline - readings
        if float(contrast.max()) < 19:
            raise ValueError(
                f"Major ruler witness {label * 10} bulks into background in source {role}."
            )
        strong = contrast > 0.52 * contrast.max()
        est = float(np.average(np.arange(a, b)[strong] + 0.5, weights=contrast[strong]))
        seen.append([label, est])
    k, o = np.polyfit([p[0] for p in seen], [p[1] for p in seen], 1)
    residual = float(max(abs(k * i + o - p) for i, p in seen))
    if residual > 1.1 or not -134 < k < -130:
        raise ValueError(
            "The visible ruler graduations are not readable at regular pitch."
        )
    sx = (820, 851) if role == 2 else (870, 913)
    rgb_profile = photo[:, sx[0] : sx[1]].mean(axis=1)
    r, g, b = rgb_profile.T
    top, bottom = span((r - g > 22) & (g - b > 25) & (r > 118), 900)
    arrow = photo[597:620, center - 95 : center - 71]
    pale = arrow.min(axis=2) > 157
    hits = np.where(pale)[0]
    if len(hits) < 20:
        raise ValueError(
            "The fixed pale rim pointer is missing from its visible position."
        )
    rim = float(hits.mean() + 597 + 0.5)
    if abs(rim - top) > 2.1:
        raise ValueError(
            "The fixed rim pointer does not agree with the visible rim elevation."
        )
    return {
        "depth": float((rim - o) / k),
        "height": float((bottom - top) / abs(k)),
        "visible_major_ticks": seen,
        "rim_pointer_px": rim,
        "body_limits_px": [top, bottom],
        "pitch_px_per_unit": abs(float(k)),
        "ruler_residual": residual,
    }


def read_stands(photo: np.ndarray, role: int) -> dict[str, Record]:
    results = {}
    for side, name in enumerate(GROUPS[role]):
        xoff = round(side * 877 * 2240 / 1760)
        im = photo[:, xoff : xoff + 1090]
        marks, k = pegs(im, (386, 931, 792, 980))
        rgb_outline = im.min(axis=2)
        # The painted rim uses continuous ivory lines. Its centerline lies
        # slightly inside the chart border, at half the printed stroke.
        xlo = (
            np.flatnonzero((rgb_outline[440:562, 107:132] > 179).sum(axis=0) >= 112)
            + 107
        )
        xhi = (
            np.flatnonzero((rgb_outline[440:562, 975:1001] > 179).sum(axis=0) >= 112)
            + 975
        )
        ylo = (
            np.flatnonzero((rgb_outline[887:931, 300:690] > 179).sum(axis=1) >= 364)
            + 887
        )
        if (
            min(len(xlo), len(xhi), len(ylo)) < 2
            or max(len(xlo), len(xhi), len(ylo)) > 6
        ):
            raise ValueError(f"Stand {name}'s physical placement border is weak.")
        x = float(xlo.mean() + 0.5 - 0.0165 * k)
        limit_x = float(xhi.mean() + 0.5 + 0.0165 * k)
        y = float(ylo.mean() + 0.5 + 0.0165 * k)
        floor = im[176:889, 129:976]
        r, g, b = floor.transpose(2, 0, 1)
        balls = color_parts((b > 175) & (r - g < 15) & (g - b < 14), 140, 540)
        balls = [
            row
            for row in balls
            if 15 <= row["bbox"][2] - row["bbox"][0] <= 30
            and 15 <= row["bbox"][3] - row["bbox"][1] <= 30
        ]
        if len(balls) != 3:
            raise ValueError(
                f"Not all physical steel ball faces read as circles in {name}: {balls}."
            )
        points = [p["xy"] for p in balls]
        native = [[u + 129 + xoff, v + 176] for u, v in points]
        local = [[(a - x - xoff) / k, (y - b) / k] for a, b in native]
        cx, cy = np.mean(local, axis=0)
        order = sorted(
            range(3), key=lambda i: atan2(local[i][1] - cy, local[i][0] - cx)
        )
        results[name] = {
            "centers": [local[i] for i in order],
            "native_centers": [native[i] for i in order],
            "width": (limit_x - x) / k,
            "peg_centers_px": [v + xoff for v in marks],
            "pitch_px_per_unit": k,
            "chart_origin_px": [x + xoff, y],
        }
    return results


def read_saddle(photo: np.ndarray) -> Record:
    left, top = 285, 200
    r, g, b = photo[top:908, left:1296].transpose(2, 0, 1)
    mask = (r - g > 48) & (r - b > 67) & (r > 184)
    taps = sorted(color_parts(mask, 120, 620), key=lambda row: row["xy"][0])
    if len(taps) != 2:
        raise ValueError(f"Cannot locate the two red bearing center taps: {taps}.")
    marks = [[u + left, v + top] for u, v in (row["xy"] for row in taps)]

    # Read the freely hanging line independently of the point pairs on the rack.
    wire = []
    for y in (232, 825):
        crop = photo[y - 6 : y + 7, 1374:1424].min(axis=2)
        line = np.flatnonzero((crop > 164).sum(axis=0) >= 11)
        if not 2 <= len(line) <= 12:
            raise ValueError(f"Unresolved visible plumb line at scan row {y}: {line}.")
        wire.append([float(line.mean() + 1374.5), y + 0.5])

    du, dv = [b - a for a, b in zip(*marks, strict=True)]
    ux, uy = [a - b for a, b in zip(*wire, strict=True)]
    slopes = []
    for eu, ev, ex, ey in product((-6.0, 6.0), repeat=4):
        x, y, p, q = du + eu, dv + ev, ux + ex, uy + ey
        across = -q * x + p * y
        if across <= 0:
            raise ValueError("The measured rail is perpendicular to the survey chart.")
        slopes.append((p * x + q * y) / across)
    limits = [min(slopes), max(slopes)]
    if limits[0] * limits[1] <= 0:
        raise ValueError("The mounted slope's sign is ambiguous.")
    return {
        "plumb_ratio_bounds": limits,
        "plumb_ratio": (ux * du + uy * dv) / (-uy * du + ux * dv),
        "axis_taps": marks,
        "wire_samples": wire,
    }


def read_packet(paths: dict[int, Path], state: str) -> Record:
    photos = {i: rgb(path) for i, path in paths.items()}
    top = read_plan(photos[1], state == "1")
    j = read_probe(photos[2], 2, state == "2")
    a = read_probe(photos[3], 3, state == "3")
    stands = read_stands(photos[4], 4) | read_stands(photos[5], 5)
    saddle = read_saddle(photos[6])
    if abs(j["height"] - a["height"]) > 0.028:
        raise ValueError("The independent outside thickness surveys disagree.")
    return {
        "top": top,
        "saddle": saddle,
        "gauges": {"jade": j, "amber": a},
        "stands": stands,
        "body": [*top["body"], (j["height"] + a["height"]) / 2],
        "depth_jade": j["depth"],
        "depth_amber": a["depth"],
        "jade_outer": top["jade_outer"],
        "jade_inset": top["jade_inset"],
        "amber_pocket": top["amber_pocket"],
    }
