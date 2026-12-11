"""Recover coupon spans, signed film axes, circular ink and flush outlines from RGB."""

from dataclasses import dataclass
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, label

from spatial_benchmark.dataset.cases.case_053_shrink_print.geometry import Record

Array = np.ndarray
K = 1_000_000
MM = 1000


def pixels(path: Path) -> Array:
    with Image.open(path) as pic:
        if pic.mode != "RGB":
            raise ValueError("The selected original must be a native RGB raster.")
        return np.asarray(pic).astype(np.int16)


def length(v: Array) -> float:
    return float(np.linalg.norm(v))


def unit(v: Array) -> Array:
    return v / length(v)


def sampled(rgb: Array, where: Array) -> Array:
    xy = np.floor(where).astype(int)
    return rgb[xy[..., 1], xy[..., 0]]


def region(rgb: Array, center: Array, r: int) -> tuple[Array, Array]:
    x, y = np.floor(center).astype(int)
    yy, xx = np.mgrid[y - r : y + r + 1, x - r : x + r + 1]
    return np.stack((xx + 0.5, yy + 0.5), axis=-1), rgb[yy, xx]


def box(x: float, tol: float, scale: int) -> list[int]:
    return [floor((x - tol) * scale), ceil((x + tol) * scale)]


def at_pin(rgb: Array, expected: Array, kind: str = "ruler") -> Array:
    xy, cols = region(rgb, expected, 8 if kind == "ruler" else 13)
    if kind == "ruler":
        bright = cols.mean(axis=2)
        lo = np.median(bright[7:10, 7:10])
        hi = np.percentile(bright, 70)
        mask = (bright < (lo + hi) / 2) & (np.linalg.norm(xy - expected, axis=2) < 6.4)
    else:
        mask = (cols[..., 1] - cols[..., 0] > 13) & (cols[..., 1] - cols[..., 2] > 12)
        mask &= np.linalg.norm(xy - expected, axis=2) < 13
    pts = xy[mask]
    if len(pts) < 10:
        raise ValueError(
            f"Fewer than ten decoded witness pixels for {kind} at {expected}."
        )
    seen = (pts.min(axis=0) + pts.max(axis=0)) / 2
    if length(seen - expected) > 3.2:
        raise ValueError(f"The decoded {kind} mark departs from its registered crop.")
    return seen


def rule_read(rgb: Array, probe: Record) -> tuple[Array, float, list[list[float]]]:
    first, last = (at_pin(rgb, np.array(p)) for p in probe["endpoints_xyz"])
    diff = last - first
    return (
        unit(diff),
        length(diff) / probe["distance_mm"],
        [first.tolist(), last.tolist()],
    )


def tick(rgb: Array, origin: Array, axis: Array) -> Array:
    ninety = np.array((-axis[1], axis[0]))
    offsets = np.arange(-7, 8, 0.25)
    center = origin + offsets[:, None] * axis
    support = center[:, None, :] + np.arange(-5, 6)[None, :, None] * ninety
    signal = np.median(sampled(rgb, support).mean(axis=-1), axis=1)
    dark = offsets[signal < 100]
    if not 0.5 < np.ptp(dark) < 6:
        raise ValueError(f"Gauge tick has no unique dark line near {origin}.")
    return origin + (dark.min() + dark.max()) / 2 * axis


def gauge(rgb: Array, meta: Record, allowance: float) -> Record:
    recovered = []
    spans = []
    errors = []
    for row in meta["gauges"]:
        direction, mm_scale, ruler = rule_read(rgb, row["rule"])
        a, b = [tick(rgb, np.array(p), direction) for p in row["ends_xyz"]]
        w = float(np.dot(b - a, direction))
        spans.append(w / mm_scale)
        d = row["rule"]["distance_mm"]
        rule = d * mm_scale
        e = 2 * allowance
        errors.append([d * (w - e) / (rule + e), d * (w + e) / (rule - e)])
        recovered.append(
            {
                "gauge_endpoints_px": [a.tolist(), b.tolist()],
                "rule_pins_px": ruler,
                "measured_span_mm": w / mm_scale,
            }
        )
    # Gauge length ratios also benefit from the same fixed scale and axial lens.
    before, after = errors
    observed = spans[1] / spans[0]
    # The unconstrained two-ruler interval is retained as a metrology check.
    independent = [after[0] / before[1], after[1] / before[0]]
    p, q = recovered
    first = np.array(p["gauge_endpoints_px"])
    second = np.array(q["gauge_endpoints_px"])
    a, b = length(first[1] - first[0]), length(second[1] - second[0])
    same = [
        (b - 2 * allowance) / (a + 2 * allowance),
        (b + 2 * allowance) / (a - 2 * allowance),
    ]
    low, high = max(independent[0], same[0]), min(independent[1], same[1])
    if not 0.50 < low < high < 0.95 or not 496 < spans[0] < 504:
        raise ValueError(
            f"Unreadable gauge span or unsupported common millimetre scale: {spans}."
        )
    return {
        "factors_ppm": [floor(low * K), ceil(high * K)],
        "read_factor": round(observed, 8),
        "span_bands_mm": errors,
        "gauge_rows": recovered,
        "both_gauges_use_one_orthographic_scale": True,
    }


@dataclass(frozen=True)
class Frame:
    center: Array
    u: Array
    v: Array
    scale: float
    provenance: Record

    def map(self, p: Array) -> Array:
        return (
            np.stack(((p - self.center) @ self.u, (p - self.center) @ self.v), axis=-1)
            / self.scale
        )

    def rotate(self, p: Array) -> Array:
        return np.stack((p @ self.u, p @ self.v), axis=-1)


def colored_axis(
    rgb: Array, at: Array, scale: float, color: str
) -> tuple[Array, Record]:
    xy, vals = region(rgb, at, ceil(130 * scale))
    r = np.linalg.norm(xy - at, axis=-1)
    if color == "blue":
        hue = (vals[..., 2] - vals[..., 0] > 28) & (vals[..., 2] - vals[..., 1] > 13)
    else:
        hue = (vals[..., 0] - vals[..., 2] > 31) & (vals[..., 0] - vals[..., 1] > 24)
    xy = xy[hue & (r > 22 * scale) & (r < 124 * scale)]
    if len(xy) < 150:
        raise ValueError(
            f"Missing the complete {color} direction at the alignment cross."
        )
    origin = xy.mean(axis=0)
    _, _, vec = np.linalg.svd(xy - origin, full_matrices=False)
    v = vec[0]
    along = (xy - at) @ v
    if -along.min() > along.max():
        v = -v
        along = -along
    if along.max() + along.min() < 11 * scale:
        raise ValueError(f"The detected {color} mark has no signed arrow tip.")
    edge = xy[along > along.max() - 7 * scale].mean(axis=0)
    a, b = (xy[along < -65 * scale].mean(axis=0), xy[along > 65 * scale].mean(axis=0))
    return v, {
        "tip_px": edge.tolist(),
        "segment_px": [a.tolist(), b.tolist()],
        "directed_extent_px": [float(along.min()), float(along.max())],
    }


def calibrated(rgb: Array, meta: Record) -> Frame:
    rules = [rule_read(rgb, r) for r in meta["rulers"]]
    dx, dy = [r[0] for r in rules]
    scales = [r[1] for r in rules]
    if abs(float(dx @ dy)) > 0.004 or max(scales) / min(scales) > 1.004:
        raise ValueError(
            "The two photographed rules do not bind the metric tray plane."
        )
    scale = float(np.mean(scales))
    center = at_pin(rgb, np.array(meta["origin_xyz"]), "origin")
    u, blue = colored_axis(rgb, center, scale, "blue")
    v, red = colored_axis(rgb, center, scale, "red")
    if np.linalg.det(np.stack((u, v))) > -0.999 or abs(u @ v) > 0.012:
        raise ValueError("The two marked directions failed signed orthogonality.")
    # Correct the small independent RGB fits to their shared orthogonal chart.
    u = unit(u + np.array((-v[1], v[0])))
    v = np.array((u[1], -u[0]))
    return Frame(
        center,
        u,
        v,
        scale,
        {
            "center_px": center.tolist(),
            "blue": blue,
            "red": red,
            "u_px": u.tolist(),
            "v_px": v.tolist(),
            "rules_px": [r[2] for r in rules],
            "scale_px_per_mm": scale,
        },
    )


def circle(rgb: Array, witness: Record, frame: Frame) -> Record:
    p = np.array(witness["center_xyz"])
    near_radius = length(p - np.array(witness["ray_xyz"]))
    xy, vals = region(rgb, p, ceil(near_radius + 9))
    center = np.median(sampled(rgb, p + np.array([[-4, -4], [0, 0], [4, 4]])), axis=0)
    mask = np.linalg.norm(vals - center, axis=2) < 24
    groups, _ = label(mask)
    iy, ix = [n // 2 for n in mask.shape]
    ident = groups[iy, ix]
    if ident == 0:
        raise ValueError("The center is outside the printed ink.")
    body = groups == ident
    mask = body & ~binary_erosion(body)
    edge = xy[mask]
    relative = edge - p
    matrix = np.column_stack(
        (2 * relative[:, 0], 2 * relative[:, 1], np.ones(len(relative)))
    )
    fit = np.linalg.lstsq(matrix, (relative**2).sum(axis=1), rcond=None)[0]
    detector = p + fit[:2]
    radii = np.linalg.norm(edge - detector, axis=1)
    if np.ptp(radii) > 3.0 or abs(float(np.median(radii)) - near_radius) > 3:
        raise ValueError(
            "The full traced ink boundary is missing part of its measured circle."
        )
    radius = (float(np.median(radii)) + 0.45) / frame.scale
    pos = frame.map(detector)
    return {
        "spot_px": detector.tolist(),
        "center_mm": pos.tolist(),
        "radius_mm": radius,
        "line_fit_residual_px": float(np.std(radii)),
    }


def edge_line(
    rgb: Array, a: Array, b: Array, outside_test: Array
) -> tuple[Array, Array]:
    normal = np.array((-unit(b - a)[1], unit(b - a)[0]))
    if normal @ outside_test < 0:
        normal = -normal
    span = np.arange(-9, 9, 0.25)
    origin = a + (b - a) * np.arange(0.10, 0.92, 0.07)[:, None]
    pts = origin[:, None, :] + span[None, :, None] * normal
    cols = sampled(rgb, pts).mean(axis=2)
    hi, lo = np.median(cols[:, :10], axis=1), np.median(cols[:, -10:], axis=1)
    if min(hi - lo) < 11:
        raise ValueError(
            f"A flush outline lacks two distinct colors. Native boundary {a}–{b}, strengths {hi - lo}."
        )
    wall = []
    for row, high, low, seed in zip(cols, hi, lo, origin, strict=True):
        transition = np.flatnonzero(row > (high + low) / 2)
        if len(transition) == 0 or transition[-1] in (0, len(span) - 1):
            raise ValueError("An inset has lost a finite edge in its search interval.")
        follow = (span[transition[-1]] + span[transition[-1] + 1]) / 2
        wall.append(seed + follow * normal)
    points = np.array(wall)
    center = points.mean(axis=0)
    _, _, axes = np.linalg.svd(points - center, full_matrices=False)
    fitted = axes[1]
    if fitted @ normal < 0:
        fitted = -fitted
    return center, fitted


def panel(rgb: Array, witness: Record, frame: Frame) -> Record:
    corners = np.array(witness["corners_xyz"])
    near = corners.mean(axis=0)
    lines = [
        edge_line(
            rgb,
            corners[i],
            corners[(i + 1) % 4],
            (corners[i] + corners[(i + 1) % 4]) / 2 - near,
        )
        for i in range(4)
    ]
    bound = []
    for j in range(4):
        a, n = lines[j]
        b, m = lines[(j + 1) % 4]
        bound.append(np.linalg.solve(np.stack((n, m)), np.array((a @ n, b @ m))))
    bounds = np.array(bound)
    center = bounds.mean(axis=0)
    result = []
    for j in (1, 3, 2, 0):
        p, n = lines[j]
        result.append(
            {
                "normal": frame.rotate(n).tolist(),
                "half_mm": float((p - center) @ n / frame.scale),
            }
        )
    return {
        "center_mm": frame.map(center).tolist(),
        "fitted_corners_px": bounds.tolist(),
        "sides": result,
    }


def read_role(path: Path, row: Record, allowance: float) -> Record:
    rgb = pixels(path)
    data = row["witness_pixels"]
    if row["role"] in (1, 2):
        return gauge(rgb, data, allowance)
    frame = calibrated(rgb, data)
    if row["role"] == 3:
        observations = {
            name: circle(rgb, info, frame) for name, info in data["dots"].items()
        }
    else:
        observations = {
            name: panel(rgb, info, frame) for name, info in data["panels"].items()
        }
    return {"frame": frame.provenance, "observed": observations}


def read_packet(
    paths: dict[int, Path], rows: dict[int, Record], allowance: float
) -> Record:
    return {
        str(role): read_role(paths[role], rows[role], allowance) for role in range(1, 6)
    }
