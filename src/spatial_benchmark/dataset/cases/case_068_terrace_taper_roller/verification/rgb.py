"""Recover independent metric and handedness cues from native photographs."""

from math import hypot
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record


def region(a: np.ndarray, p: list[float], w: int, h: int | None = None) -> np.ndarray:
    x, y = (round(t) for t in p)
    h = w if h is None else h
    return a[y - h : y + h + 1, x - w : x + w + 1]


def centroid(mask: np.ndarray) -> tuple[float, float]:
    rows, cols = np.where(mask)
    if len(rows) < 5:
        raise ValueError("The source landmark lacks a measurable outline.")
    return float((min(cols) + max(cols)) / 2), float((min(rows) + max(rows)) / 2)


def get_scale(a: np.ndarray, chart: Record, shrink: float) -> tuple[float, list[float]]:
    marks = chart["marks"]
    pts = []
    contrast = []
    for u, v in (marks[0], marks[-1]):
        w = max(2, round(9 * shrink))
        spot = region(a, [u, v], w, max(2, round(5 * shrink)))
        brightness = spot.mean(axis=2)
        score = float(brightness.max() - brightness.min())
        if score < 62:
            raise ValueError(
                f"An endpoint of the physical gauge scale lacks contrast: {score}"
            )
        x, _ = centroid(brightness > brightness.min() + 0.58 * score)
        pts.append(round(u) - w + x)
        contrast.append(score)
    return (pts[1] - pts[0]) / chart["length_m"], contrast


def rim(a: np.ndarray, r: Record, shrink: float) -> Record:
    scale, guards = get_scale(a, r["scale"], shrink)
    center = np.array(r["center"])
    span = float(np.linalg.norm(np.array(r["true_edge_probe"]) - center))
    directions = [np.array(k) for k in [(1, 0), (-1, 0), (0, 1), (0, -1)]]
    values = []
    contrasts = []
    for axis in directions:
        radii = np.arange(round(span - 19 * shrink), round(span + 19 * shrink))
        xy = np.rint(center + radii[:, None] * axis).astype(int)
        b = a[xy[:, 1], xy[:, 0]].max(axis=1)
        high = float(np.percentile(b[: max(4, len(b) // 2 - 1)], 83))
        low = float(np.median(b[-max(4, len(b) // 3) :]))
        if high - low < 40:
            raise ValueError(
                f"The actual outer rim contour cannot be measured: {axis} {high} {low}"
            )
        edge = radii[np.where(b > (high + low) * 0.5)[0][-1]]
        values.append(float(edge))
        contrasts.append(high - low)
    radii = [v / scale for v in values]
    if max(radii) - min(radii) > 0.016:
        raise ValueError(f"Noncircular apparent rim: {radii}")
    seam = region(a, r["seam"], max(2, round(4 * shrink)))
    if float(np.median(seam[:, :, 0] - seam[:, :, 1])) < 24:
        raise ValueError("No attached material line on the shown end of the drum.")
    return {
        "radius_m": float(np.mean(radii)),
        "radii_m": radii,
        "scale_luminance": guards,
        "outer_contour_guards": contrasts,
    }


def axle(a: np.ndarray, r: Record, shrink: float) -> Record:
    scale, guards = get_scale(a, r["scale"], shrink)
    found = []
    for n, marker in enumerate(r["shoulders"]):
        width = max(3, round(11 * shrink))
        p = region(a, marker, width, max(3, round(14 * shrink)))
        R, G, B = p.transpose(2, 0, 1)
        by_color = (R - G > 28) & (R - B > 47) if n == 0 else (G - R > 27) & (G - B > 4)
        x, _ = centroid(by_color)
        found.append(round(marker[0]) - width + x)
    span = (found[1] - found[0]) / scale
    if span < 0.70:
        raise ValueError("The measured axle shoulders fail to register the span.")
    return {"span_m": span, "shoulder_centers": found, "scale_guards": guards}


def shape_key(
    a: np.ndarray, p: list[float], shrink: float, tag: str, chart_scale: float
) -> Record:
    w = max(8, round(chart_scale * 0.105))
    b = region(a, p, w)
    R, G, B = b.transpose(2, 0, 1)
    condition = (
        (G - R > 26) & (B - R > 18) & (G - B > -12)
        if tag == "triangle"
        else (B - R > 29) & (B - G > 18)
    )
    y, x = np.where(condition)
    u, v = centroid(condition)
    width, height = int(np.ptp(x) + 1), int(np.ptp(y) + 1)
    density = float(condition.sum() / (width * height))
    if not (0.30 < density < 0.75 if tag == "triangle" else 0.76 < density <= 1):
        raise ValueError(
            f"The two differently shaped fiducials do not classify in RGB: {tag} {density}."
        )
    return {
        "center": [round(p[0]) - w + u, round(p[1]) - w + v],
        "density": density,
        "minimum_arm_px": min(width, height),
    }


def toe(a: np.ndarray, r: Record, shrink: float, chart_scale: float) -> Record:
    radius = max(5, round(chart_scale * 0.056))
    p = r["toe"]
    b = region(a, p, radius)
    R, G, B = b.transpose(2, 0, 1)
    loc = centroid((R - G > 21) & (R - B > 45))
    ref = [round(x) - radius + c for x, c in zip(p, loc, strict=True)]
    keys = {
        name: shape_key(a, v, shrink, name, chart_scale)
        for name, v in r["keys"].items()
    }
    left = np.array(keys["triangle"]["center"]) - ref
    right = np.array(keys["square"]["center"]) - ref
    sign = float(
        (left[0] * right[1] - left[1] * right[0])
        / np.linalg.norm(left)
        / np.linalg.norm(right)
    )
    if abs(sign) < 0.55:
        raise ValueError("The real two-key frame fails to lock handedness.")
    return {"toe": ref, "keys": keys, "handedness_sine": sign}


def start(a: np.ndarray, r: Record, shrink: float) -> Record:
    ref = toe(a, r, shrink, a.shape[1] / 2.81)
    x = round((r["tip"][0] + r["tail"][0]) / 2)
    y = round(ref["toe"][1])
    h = round(a.shape[1] * 0.138)
    w = round(a.shape[1] * 0.046)
    strip = a[max(0, y - h) : y + h, x - w : x + w]
    lit = strip.mean(axis=2)
    above = int((lit[: h - 5] > 171).sum())
    below = int((lit[h + 5 :] > 171).sum())
    if max(above, below) < 125 or min(above, below) > 0.12 * max(above, below):
        raise ValueError(
            f"No single physical arrow points from the starting datum: {above}, {below}"
        )
    sight = region(
        a, r["seam_witness"], max(8, round(27 * shrink)), max(1, round(2 * shrink))
    )
    color = sight[:, :, 0] - sight[:, :, 1]
    if float(np.mean(color > 39)) < 0.62:
        raise ValueError(
            "Physical painted material is absent through the inspection slit."
        )
    # The physical floor y sign flips when the frame is viewed from below.
    screen_up = 1 if above > below else -1
    physical = screen_up * (-1 if ref["handedness_sine"] > 0 else 1)
    return ref | {
        "arrow_counts": [above, below],
        "screen_up_sign": screen_up,
        "physical_sense": physical,
        "material_seam_rgb_guard": float(np.median(color)),
    }


def plan(a: np.ndarray, r: Record, shrink: float) -> Record:
    scale, cal = get_scale(a, r["scale"], shrink)
    reg = toe(a, r, shrink, scale)
    out = {}
    for label, item in r["patches"].items():
        center = item["center"]
        estimate = hypot(item["rim"][0] - center[0], item["rim"][1] - center[1])
        search = round(estimate * 1.21 + 5 * shrink)
        box = region(a, center, search)
        sample = region(
            a,
            [center[0] + estimate * 0.43, center[1] + estimate * 0.38],
            max(2, round(4 * shrink)),
        )
        pigment = np.median(sample.reshape(-1, 3), axis=0)
        criteria = np.max(abs(box - pigment), axis=2) < 25
        yy, xx = np.where(criteria)
        u, v = centroid(criteria)
        if len(xx) < 70:
            raise ValueError(f"Missing actual paint patch {label}.")
        width, height = np.ptp(xx) + 1, np.ptp(yy) + 1
        if abs(width - height) > 4 * shrink + 1:
            raise ValueError(
                f"The measured floor patch is not circular: {label} {width} {height}."
            )
        point = [round(px) - search + yz for px, yz in zip(center, (u, v), strict=True)]
        x = (point[0] - reg["toe"][0]) / scale
        y = (reg["toe"][1] - point[1]) / scale
        rr = float((width + height) / 4 / scale)
        out[label] = {"x": x, "y": y, "radius": rr}
    return reg | {"patches": out, "scale_guard": cal}


def read(
    role: int, path: Path, chart: Record, unsigned_width: int | None = None
) -> Record:
    with Image.open(path) as src:
        solid = src.convert("RGB")
    shrink = 1 if unsigned_width is None else unsigned_width / solid.width
    if unsigned_width is not None:
        solid = solid.resize(
            (unsigned_width, round(solid.height * shrink)), Image.Resampling.LANCZOS
        )
    a = np.asarray(solid, dtype=float)

    def scale(item: dict | list | float) -> dict | list | float:
        if isinstance(item, dict):
            return {k: v if k == "length_m" else scale(v) for k, v in item.items()}
        if isinstance(item, list):
            return [scale(x) for x in item]
        return float(item) * shrink

    available = scale(chart)
    if role < 3:
        return rim(a, available, shrink)
    return (axle, start, plan)[role - 3](a, available, shrink)
