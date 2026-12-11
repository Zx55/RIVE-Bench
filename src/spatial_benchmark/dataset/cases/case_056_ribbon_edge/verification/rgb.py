"""Decode keyed ribbon measurements from the five native originals."""

from functools import lru_cache
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import label

from spatial_benchmark.dataset.cases.case_056_ribbon_edge.geometry import Record

Array = np.ndarray
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def pixels(path: Path) -> Array:
    with Image.open(path) as pic:
        if pic.mode != "RGB":
            raise ValueError(
                "The selected original must have three native color channels."
            )
        return np.asarray(pic).astype(np.int16)


def norm(x: Array) -> float:
    return float(np.linalg.norm(x))


def local(rgb: Array, seed: Array, r: int) -> tuple[Array, Array]:
    x, y = np.floor(seed).astype(int)
    yy, xx = np.mgrid[y - r : y + r + 1, x - r : x + r + 1]
    if (
        yy.min() < 0
        or xx.min() < 0
        or yy.max() >= rgb.shape[0]
        or xx.max() >= rgb.shape[1]
    ):
        raise ValueError("The needed fiducial leaves its complete camera crop.")
    return np.stack((xx + 0.5, yy + 0.5), axis=-1), rgb[yy, xx]


def pin(rgb: Array, seed: Array, color: str = "dark") -> Array:
    xy, val = local(rgb, seed, 12 if color == "green" else 8)
    if color == "green":
        use = (val[..., 1] - val[..., 0] > 14) & (val[..., 1] - val[..., 2] > 6)
    else:
        gray = val.mean(axis=2)
        use = gray < (np.percentile(gray, 20) + np.percentile(gray, 80)) / 2
    use &= np.linalg.norm(xy - seed, axis=2) < (11 if color == "green" else 5.9)
    pts = xy[use]
    if len(pts) < 7:
        raise ValueError(f"No visible {color} witness at the calibrated crop {seed}.")
    measured = (pts.max(axis=0) + pts.min(axis=0)) / 2
    if norm(measured - seed) > 4:
        raise ValueError(f"An observed {color} witness lies outside its likely crop.")
    return measured


def ring(rgb: Array, data: Record) -> Record:
    green = pin(rgb, np.array(data["green_xyz"]), "green")
    pts = []
    for xy in data["holes_xyz"]:
        q = pin(rgb, np.array(xy))
        pts.append(q.tolist())
    return {"green_px": green.tolist(), "bores_px": pts, "bore_count": len(pts)}


def tracer(rgb: Array, expect: Array) -> Record:
    xy, val = local(rgb, expect, 10)
    red = (val[..., 0] - val[..., 2] > 28) & (val[..., 0] - val[..., 1] > 20)
    blue = (val[..., 2] - val[..., 0] > 26) & (val[..., 2] - val[..., 1] > 10)
    n_red, n_blue = int(red.sum()), int(blue.sum())
    if max(n_red, n_blue) < 11 or min(n_red, n_blue) > max(n_red, n_blue) * 0.18:
        raise ValueError(
            f"The local tracer at {expect.tolist()} is not distinguishable: red={n_red}, blue={n_blue}."
        )
    use = red if n_red > n_blue else blue
    mark = xy[use].mean(axis=0)
    return {
        "color": "orange" if n_red > n_blue else "blue",
        "visible_center_px": mark.tolist(),
        "strong_color_pixels": max(n_red, n_blue),
    }


def glyph_mask(mask: Array) -> Array:
    ready, idx = label(mask)
    if idx == 0:
        raise ValueError("No legible tonal glyph in an engraved number.")
    sizes = np.bincount(ready.ravel())
    sizes[0] = 0
    shape = np.argwhere(ready == int(np.argmax(sizes)))
    y0, x0 = shape.min(axis=0)
    y1, x1 = shape.max(axis=0)
    crop = mask[y0 : y1 + 1, x0 : x1 + 1]
    if crop.size < 19:
        raise ValueError("A printed length digit is too small for metrology.")
    return (
        np.asarray(
            Image.fromarray(crop.astype(np.uint8) * 255).resize(
                (32, 46), Image.Resampling.LANCZOS
            )
        )
        / 255
    )


@lru_cache
def templates() -> tuple[Array, ...]:
    font = ImageFont.truetype(FONT, 80)
    shapes = []
    for digit in range(10):
        pic = Image.new("L", (114, 115), 0)
        ImageDraw.Draw(pic).text((57, 57), str(digit), font=font, fill=255, anchor="mm")
        shapes.append(glyph_mask(np.asarray(pic) > 126))
    return tuple(shapes)


def plaque(rgb: Array, seeds: list[list[float]]) -> Record:
    a, b, c = np.asarray(seeds)
    step = (norm(b - a) + norm(c - b)) / 2
    vals = []
    for q in (a, b, c):
        _, part = local(rgb, q, ceil(0.64 * step))
        width = round(0.42 * step)
        x = part.shape[1] // 2
        patch = part[:, x - width : x + width + 1].mean(axis=2)
        hi = float(np.percentile(patch, 73))
        lo = float(np.percentile(patch, 6))
        if hi - lo < 14:
            raise ValueError("An engraved length digit lacks luminance contrast.")
        mask = glyph_mask(patch < lo + 0.48 * (hi - lo))
        ranks = np.argsort([np.mean(abs(mask - t)) for t in templates()])
        errors = [float(np.mean(abs(mask - templates()[int(i)]))) for i in ranks[:2]]
        if errors[0] > 0.285 or errors[1] - errors[0] < 0.016:
            raise ValueError(
                f"Ambiguous visually read length digit near {q}: {ranks[:3]}, {errors}."
            )
        vals.append(
            {"digit": int(ranks[0]), "glyph_px": q.tolist(), "template_errors": errors}
        )
    result = int("".join(str(i["digit"]) for i in vals))
    if not 250 < result < 850:
        raise ValueError("Unexpected physical plaque measurement.")
    return {
        "mm": result,
        "digits": vals,
        "min_fit_gap": min(
            x["template_errors"][1] - x["template_errors"][0] for x in vals
        ),
    }


def return_role(rgb: Array, probes: Record, role: int) -> Record:
    keys = {k: ring(rgb, r) for k, r in probes["keys"].items()}
    if any(q["bore_count"] != role for q in keys.values()):
        raise ValueError("Return lost its matching single or double key.")
    marks = {
        k: tracer(rgb, np.asarray(area))
        for k, area in probes["tracer_gate_xyz"].items()
    }
    swap = marks["upper"]["color"] != marks["lower"]["color"]
    number = plaque(rgb, probes["length_glyphs_xyz"])
    return {
        "swaps_fixed_green_side": swap,
        "mouth_keys": keys,
        "local_tracers": marks,
        "edge_length": number,
    }


def rule(rgb: Array, probes: Record) -> tuple[Array, Array, float, Record]:
    a, b = (pin(rgb, np.asarray(p)) for p in probes["endpoints_xyz"])
    interval = float(probes["distance_mm"])
    return (
        a,
        (b - a) / norm(b - a),
        norm(b - a) / interval,
        {
            "zero_px": a.tolist(),
            "finish_px": b.tolist(),
            "calibrated_distance_mm": interval,
            "scale_px_per_mm": norm(b - a) / interval,
        },
    )


def bracket(n: float, tol: float) -> list[int]:
    return [floor(n - tol), ceil(n + tol)]


def bank_role(rgb: Array, probes: Record, allowance: int) -> Record:
    a, u, f, chart = rule(rgb, probes["rule"])
    keys = [ring(rgb, k) for k in probes["keys"]]
    frame = np.asarray(keys[1]["green_px"]) - np.asarray(keys[0]["green_px"])
    if float(frame @ u) < 850 * f or [q["bore_count"] for q in keys] != [1, 2]:
        raise ValueError("The straight survey lacks the common signed return keys.")
    coords = {}
    mid = (
        np.asarray(probes["keys"][0]["axis_xyz"])
        + np.asarray(probes["keys"][1]["axis_xyz"])
    ) / 2
    toward = np.array((-u[1], u[0]))
    if (np.asarray(keys[0]["green_px"]) - mid) @ toward < 0:
        toward = -toward
    for letter, box in probes["clasps"].items():
        xy = pin(rgb, np.asarray(box["center_xyz"]))
        position = float((xy - a) @ u) / f
        side = bool((xy - mid) @ toward < 0)
        if abs((xy - mid) @ toward) < 37 * f:
            raise ValueError(
                "An apparent clasp lies too near the ambiguous center line."
            )
        uncertainty = 2 * allowance / f + 1.0 + abs(position) * 0.0036
        coords[letter] = {
            "center_px": xy.tolist(),
            "from_left_mm": position,
            "x_band_mm": bracket(position, uncertainty),
            "plain_side": side,
        }
    return {
        "ruler": chart,
        "mouth_keys": keys,
        "bank_span_mm": bracket(float(frame @ u) / f, 4.0 + allowance / f),
        "clasps": coords,
    }


def end_tick(rgb: Array, points: Array, axis: Array) -> Array:
    roof = points.copy()
    across = np.array((-axis[1], axis[0]))
    yy, xx = np.mgrid[-5:6, -6:7]
    trail = points + yy[..., None] * across + xx[..., None] * axis
    idx = np.floor(trail).astype(int)
    shade = rgb[idx[..., 1], idx[..., 0]].mean(axis=-1)
    profile = np.median(shade, axis=0)
    dark = (
        np.flatnonzero(
            profile < (np.percentile(profile, 20) + np.percentile(profile, 85)) / 2
        )
        - 6
    )
    if len(dark) < 1 or len(dark) > 6:
        raise ValueError("One stock tape end needs a continuous dark physical line.")
    roof += axis * (float(dark.min() + dark.max()) / 2)
    return roof


def stock_role(rgb: Array, probes: Record, allowance: int) -> Record:
    _, axis, scale, chart = rule(rgb, probes["rule"])
    p, q = [end_tick(rgb, np.asarray(x), axis) for x in probes["tape_ends_xyz"]]
    distance = float((q - p) @ axis)
    measured = distance / scale
    margin = 2 * allowance / scale + measured * 0.0036 + 1
    return {
        "ruler": chart,
        "physical_ends_px": [p.tolist(), q.tolist()],
        "tape_mm": measured,
        "stock_band_mm": bracket(measured, margin),
    }


def read_role(path: Path, row: Record, allowance: int) -> Record:
    img = pixels(path)
    role = row["role"]
    raw = row["witness_pixels"]
    if role < 3:
        return return_role(img, raw, role)
    if role < 5:
        return bank_role(img, raw, allowance)
    return stock_role(img, raw, allowance)


def read_packet(
    paths: dict[int, Path], meta: dict[int, Record], allowance: int
) -> Record:
    return {str(i): read_role(paths[i], meta[i], allowance) for i in range(1, 6)}
