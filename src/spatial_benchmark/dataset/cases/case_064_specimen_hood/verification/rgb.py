"""Read true optical focus, whole enamel rims, the hood profile and the socket sign."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_064_specimen_hood.geometry import (
    LAYOUT,
    Record,
)

UM_PER_M = 1_000_000
WIDTH = round(LAYOUT["width"] * LAYOUT["unit_mm"] * 1000)
LENGTH = round(LAYOUT["height"] * LAYOUT["unit_mm"] * 1000)


def pixels(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGB"), dtype=np.int16)


def points_to_scale(value: Record | list, scale: float, key: str = "") -> Record | list:
    if isinstance(value, dict):
        return {
            k: points_to_scale(v, scale, k) if isinstance(v, (dict, list)) else v
            for k, v in value.items()
        }
    if (
        (key == "xyz" or key.endswith("_xyz"))
        and len(value) == 2
        and all(type(v) in (int, float) for v in value)
    ):
        return [n * scale for n in value]
    return [
        points_to_scale(v, scale, key) if isinstance(v, (dict, list)) else v
        for v in value
    ]


def section(
    array: np.ndarray, x: float, y: float, dx: float, dy: float
) -> tuple[np.ndarray, int, int]:
    i, j = max(0, floor(x - dx)), max(0, floor(y - dy))
    return array[j : ceil(y + dy), i : ceil(x + dx)], i, j


def target_contrast(im: np.ndarray, point: list[float], ratio: float) -> float:
    region, _, _ = section(im, *point, 0.0036 * ratio, 0.00205 * ratio)
    luminance = region.mean(axis=-1)
    return round(float(luminance.std()), 4)


def marker_x(im: np.ndarray, point: list[float], ratio: float) -> float:
    field, x0, _ = section(im, *point, 0.0031 * ratio, 0.0031 * ratio)
    y, x = np.nonzero(field.mean(axis=-1) > 148)
    if x.size < 12:
        raise ValueError(f"The asymmetric datum at {point} is unreadable.")
    observed = x0 + float(x.mean()) + 0.5
    if abs(observed - point[0]) > 0.00115 * ratio:
        raise ValueError(
            "The actual datum center is too far from its projected mechanical center."
        )
    return observed


def normalize_endpoint(
    point: float, axes: tuple[float, float], edge: float, datum: float, span: int
) -> list[int]:
    v = []
    for dx, da, db in product((-1, 1), repeat=3):
        a, b = axes[0] + da * datum, axes[1] + db * datum
        v.append(span * ((point + dx * edge) - a) / (b - a))
    return [floor(min(v)), ceil(max(v))]


def specimen_extent(
    image: np.ndarray, part: Record, pitch: float, radius_px: float, anchor_px: float
) -> Record:
    u, v = part["checker_xyz"]
    rx = (part["extrema_xyz"][1][0] - part["extrema_xyz"][0][0]) / 2
    cols = [marker_x(image, p, pitch) for p in part["datum_xyz"]]
    area, i, j = section(
        image, u, v, rx + max(4, 0.0019 * pitch), rx + max(4, 0.0019 * pitch)
    )
    white = area.mean(axis=-1)
    # A local midpoint rule preserves the full dim oval under camera blur.
    lo = float(np.quantile(white, 0.16))
    hi = float(np.quantile(white, 0.87))
    if hi - lo < 36:
        raise ValueError("The enamel contour lacks stable separation from the tray.")
    y, x = np.nonzero(white > (lo + hi) / 2)
    if len(x) < 145:
        raise ValueError("The complete pale specimen region is missing.")
    margins = [
        i + int(x.min()) + 0.5,
        i + int(x.max()) + 0.5,
        j + int(y.min()) + 0.5,
        j + int(y.max()) + 0.5,
    ]
    xbands = [
        normalize_endpoint(m, (cols[0], cols[1]), radius_px, anchor_px, WIDTH)
        for m in margins[:2]
    ]
    geometry = part["extrema_xyz"]
    classified = (geometry[0][0], geometry[1][0], geometry[3][1], geometry[2][1])
    if any(
        abs(p - q) > radius_px + anchor_px
        for p, q in zip(margins, classified, strict=True)
    ):
        raise ValueError(
            f"RGB silhouette at {(u, v)} does not recover its whole rim: {margins}, expected {classified}."
        )
    ydatums = sorted([part["well_corners_xyz"][0][1], part["well_corners_xyz"][2][1]])
    ybands = [
        normalize_endpoint(m, (ydatums[0], ydatums[1]), radius_px, anchor_px, LENGTH)
        for m in margins[2:]
    ]
    return {
        "rim_xy_px": margins,
        "x_datums_px": cols,
        "x_span_um": xbands,
        "y_span_um_from_upper_datum": ybands,
        "rim_contrast": round(hi - lo, 4),
    }


def focus(
    image: np.ndarray, info: Record, data: Record, size: float, resize: bool
) -> Record:
    pitch = image.shape[1] / info["ortho_scale_m"]
    contrasts = {
        k: target_contrast(image, r["checker_xyz"], pitch)
        for k, r in data["references"].items()
    }
    in_focus = max(contrasts, key=contrasts.__getitem__)
    if contrasts[in_focus] < 34 or abs(contrasts["high"] - contrasts["low"]) < 19:
        raise ValueError(
            f"The recorded focus planes are insufficiently separated: {contrasts}."
        )
    results = {}
    for key, p in data["specimens"].items():
        k = target_contrast(image, p["checker_xyz"], pitch)
        error = {s: abs(k - c) for s, c in contrasts.items()}
        best = min(error, key=error.__getitem__)
        if abs(error["high"] - error["low"]) < 16:
            raise ValueError(
                f"Specimen {key}'s defocus class is ambiguous: {k}, {contrasts}."
            )
        results[key] = {
            "level": best,
            "checker_sd": k,
            "nearest_class_separation": round(abs(error["high"] - error["low"]), 4),
            **specimen_extent(image, p, pitch, size, 0.95 if resize else 1.8),
        }
    return {"focus": in_focus, "reference_sd": contrasts, "records": results}


def blade_edge(
    arr: np.ndarray, expected: float, other: float, axis: int, tolerance: float
) -> float:
    x, y = (expected, other) if axis == 1 else (other, expected)
    index = np.arange(floor(expected - tolerance), ceil(expected + tolerance) + 1)
    across = np.arange(floor(other - 4), ceil(other + 4) + 1)
    if axis == 0:
        d = arr[index[:, None], across] - arr[index[:, None] - 1, across]
    else:
        d = arr[across, index[:, None]] - arr[across, index[:, None] - 1]
    rates = np.linalg.norm(np.median(d, axis=1), axis=1)
    i = max(range(len(index)), key=lambda j: (rates[j], -abs(expected - index[j])))
    if rates[i] < 8:
        raise ValueError(f"No visible metal/void edge near {(x, y)} ({rates[i]:.1f}).")
    return float(index[i])


def mean_p(q: list[list[float]]) -> tuple[float, float]:
    return tuple((a + b) / 2 for a, b in zip(*q, strict=True))


def profile(
    im: np.ndarray, info: Record, px: Record, size: float, resize: bool
) -> Record:
    a, b = px["datum_xyz"]
    xx, yy = px["step_xyz"]
    top_low = mean_p(px["profile_low_xyz"])
    top_high = mean_p(px["profile_high_xyz"])
    margin = 2.0 if resize else 3.0
    width = image_width = im.shape[1]
    scale = width / info["ortho_scale_m"]
    # The outer side edges are read near the middle of the thick top face.
    outer_ref = top_high[1] - 0.00345 * scale
    ends = (
        blade_edge(im, a[0], outer_ref, 1, margin),
        blade_edge(im, b[0], outer_ref, 1, margin),
    )
    left, right = ends
    ya = blade_edge(im, top_low[1], top_low[0], 0, margin)
    yb = blade_edge(im, top_high[1], top_high[0], 0, margin)
    p = blade_edge(im, xx, (ya + yb) / 2, 1, margin)
    base = blade_edge(im, a[1], (left + right) / 2, 0, margin)
    skirt_row = base - 0.75 * (base - ya)
    left_inner = blade_edge(im, px["profile_low_xyz"][0][0], skirt_row, 1, margin)
    right_inner = blade_edge(im, px["profile_high_xyz"][1][0], skirt_row, 1, margin)
    axis_guard = 0.95 if resize else 1.55
    lsk = normalize_endpoint(left_inner, ends, size, axis_guard, WIDTH)
    rsk = normalize_endpoint(right_inner, ends, size, axis_guard, WIDTH)
    skirt_band = [min(lsk[0], WIDTH - rsk[1]), max(lsk[1], WIDTH - rsk[0])]
    # A camera looking along the open front yields equal horizontal and vertical scale.
    dim = {}
    for k, v in px["refs"].items():
        q = v["xyz"]
        dim[k] = blade_edge(im, q[1], q[0], 0, margin)
    bounds = {
        "lo": normalize_endpoint(
            -ya,
            (-base, -base + (right - left)),
            size,
            1.55 if not resize else 0.85,
            WIDTH,
        ),
        "hi": normalize_endpoint(
            -yb,
            (-base, -base + (right - left)),
            size,
            1.55 if not resize else 0.85,
            WIDTH,
        ),
    }
    for k, v in dim.items():
        bounds[k + "_ref"] = normalize_endpoint(
            -v,
            (-base, -base + (right - left)),
            size,
            1.55 if not resize else 0.85,
            WIDTH,
        )
    x, y = px["key_xyz"]
    sample, _, _ = section(im, x, y, 2.0 if resize else 4.0, 2.0 if resize else 4.0)
    rd, gr, bl = np.median(sample.reshape(-1, 3), axis=0)
    if rd - gr < 19 or rd - bl < 24:
        raise ValueError(
            "The actual rectangular key is not visible in the hood section."
        )
    return {
        "split_um": normalize_endpoint(p, ends, size, 0.9 if resize else 1.5, WIDTH),
        "skirt_um": skirt_band,
        "bounds": bounds,
        "key_at_left": x < (left + right) / 2,
        "section_edges_px": {
            "left": left,
            "right": right,
            "step": p,
            "datum_y": base,
            "roof_y": [ya, yb],
            "refs_y": dim,
        },
        "image_width_px": image_width,
    }


def socket(im: np.ndarray, info: Record, px: Record) -> Record:
    pitch = im.shape[1] / info["ortho_scale_m"]
    a, b = [marker_x(im, p, pitch) for p in px["datum_xyz"]]
    r, g, b_ch = np.moveaxis(im, -1, 0)
    y, x = np.nonzero((r - g > 43) & (r - b_ch > 40) & (r > 130))
    if len(x) < 95:
        raise ValueError("The keyed socket material and opening do not read.")
    cx = float(x.mean())
    return {
        "brass_side": cx < (a + b) / 2,
        "red_bounds_xy_px": [int(x.min()), int(y.min()), int(x.max()), int(y.max())],
        "x_datums_px": [a, b],
    }


def read_packet(
    files: dict[int, Path],
    facts: dict[int, Record],
    tolerance: float,
    resized: bool = False,
) -> Record:
    output = {}
    for role, path in files.items():
        im = pixels(path)
        info = facts[role]
        factor = float(Fraction(im.shape[1], info["size_px"][0]))
        px = (
            points_to_scale(info["projections"], factor)
            if resized
            else info["projections"]
        )
        if role in (1, 2):
            detail = focus(im, info, px, tolerance, resized)
        elif role == 3:
            detail = profile(im, info, px, tolerance, resized)
        elif role == 4:
            detail = socket(im, info, px)
        else:
            raise ValueError("The spare image is outside the sufficient source domain.")
        output[str(role)] = detail
    return output
