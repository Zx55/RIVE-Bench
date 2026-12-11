"""Recover the scene geometry from labeled neighborhoods in decoded RGB photographs."""

from __future__ import annotations

from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from numpy.typing import NDArray
from PIL import Image

from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds

Array = NDArray[np.float64]
Record = dict[str, Any]
X0, Y0 = -0.15, 0.14
PITCH = 0.5
HSV = {
    "red": (3, 9, 43),
    "blue": (98, 17, 47),
    "A": (15, 14, 65),
    "B": (81, 19, 57),
    "C": (166, 15, 49),
    "D": (114, 18, 59),
}


def normalize(x: Array) -> Array:
    return x / np.linalg.norm(x)


def line_image(gray: Array, p: Array, tangent: Array) -> tuple[Array, float]:
    axis = normalize(tangent)
    normal = np.array((-axis[1], axis[0]))
    positions = np.r_[np.linspace(-14, -5, 9), np.linspace(5, 14, 9)]
    offsets = np.linspace(-5, 5, 41)
    samples = p + positions[:, None, None] * axis + offsets[None, :, None] * normal
    vals = cv2.remap(
        gray.astype(np.float32),
        samples[:, :, 0].astype(np.float32),
        samples[:, :, 1].astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    )
    profile = np.median(vals, axis=0)
    best = int(np.argmin(profile))
    if best < 3 or best > len(offsets) - 4:
        return p, 0.0
    offset = offsets[best]
    base = float((np.median(profile[:5]) + np.median(profile[-5:])) / 2)
    contrast = base - float(profile[best])
    return p + offset * normal, contrast


def grid_marks(gray: Array, seeds: Record) -> tuple[Array, Array, Array]:
    grid = {
        tuple(map(int, name.split(":")[1:])): np.array(pixel, dtype=float)
        for name, pixel in seeds.items()
        if name.startswith("grout:")
    }
    xs, uv, confidence = [], [], []
    h, w = gray.shape
    for (i, j), p in grid.items():
        if not (23 < p[0] < w - 23 and 23 < p[1] < h - 23):
            continue
        a, b = grid.get((i + 1, j)), grid.get((i, j + 1))
        if a is None or b is None or i == -1:
            continue
        axes = (normalize(a - p), normalize(b - p))
        q1, c1 = line_image(gray, p, axes[0])
        q2, c2 = line_image(gray, p, axes[1])
        normals = np.array([[-v[1], v[0]] for v in axes])
        if abs(np.linalg.det(normals)) < 0.21 or min(c1, c2) < 16:
            continue
        xy = np.linalg.solve(normals, [np.dot(normals[0], q1), np.dot(normals[1], q2)])
        xs.append((X0 + PITCH * i, Y0 + PITCH * j))
        uv.append(xy)
        confidence.append(min(c1, c2))
    return np.array(xs), np.array(uv), np.array(confidence)


def fit_floor(xy: Array, uv: Array) -> tuple[Array, Array]:
    h, inlier = cv2.findHomography(xy, uv, cv2.RANSAC, 1.20)
    keep = inlier.ravel().astype(bool)
    if np.count_nonzero(keep) < 12:
        raise ValueError("Too few confirmed floor joints")
    h, _ = cv2.findHomography(xy[keep], uv[keep], 0)
    return h, keep


def project(p: Array, x: Array) -> Array:
    q = p @ np.r_[x, 1.0]
    return q[:2] / q[2]


def extend_floor(
    h: Array,
    size: tuple[int, int],
    principal_delta: tuple[float, float] = (0.0, 0.0),
) -> tuple[Array, float]:
    """Extend the floor homography with the upright direction for a level square grid."""
    cx = (size[0] - 1) / 2 + principal_delta[0]
    cy = (size[1] - 1) / 2 + principal_delta[1]
    b = h[:2, :2] - np.array((cx, cy))[:, None] * h[2, :2]
    a0, a1 = b.T
    w0, w1 = h[2, :2]
    lhs = np.array((np.dot(a0, a1), np.dot(a0, a0) - np.dot(a1, a1)))
    rhs = np.array((-w0 * w1, w1 * w1 - w0 * w0))
    square = float(np.dot(lhs, rhs) / np.dot(rhs, rhs))
    if square <= 0:
        raise ValueError("Floor vanishing lines give invalid focal length")
    f = np.sqrt(square)
    k = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]])
    a = np.linalg.solve(k, h)
    scale = np.sqrt(np.linalg.norm(a[:, 0]) * np.linalg.norm(a[:, 1]))
    pz = k @ (np.cross(a[:, 0], a[:, 1]) / scale)
    return np.column_stack((h[:, 0], h[:, 1], pz, h[:, 2])), float(f)


def on_plane(p: Array, xy: Array, z: float) -> Array:
    q = np.linalg.solve(
        np.column_stack((p[:, 0], p[:, 1], p[:, 3] + z * p[:, 2])), np.r_[xy, 1.0]
    )
    return q[:2] / q[2]


def on_upright(p: Array, uv: Array, xy: Array) -> tuple[float, float]:
    v = p @ np.r_[xy, 0, 1.0]
    d = p[:, 2]
    a = d[:2] - uv * d[2]
    b = uv * v[2] - v[:2]
    z = float(np.dot(a, b) / np.dot(a, a))
    return z, float(np.linalg.norm(project(p, np.r_[xy, z]) - uv))


def mark_rivet(rgb: Array, guess: Array, radius: int = 7) -> Array | None:
    x, y = np.rint(guess).astype(int)
    patch = rgb[
        max(0, y - radius) : y + radius + 1, max(0, x - radius) : x + radius + 1
    ].astype(float)
    if patch.shape[:2] != (2 * radius + 1, 2 * radius + 1):
        return None
    yy, xx = np.mgrid[-radius : radius + 1, -radius : radius + 1]
    r, g, b = patch.transpose(2, 0, 1)
    warm = np.minimum(r - b, g - b)
    weights = np.maximum(0, warm - 8) * ((xx**2 + yy**2) <= radius**2)
    weights *= np.clip((r - 143) / 28, 0, 1)
    total = weights.sum()
    if total < 17:
        return None
    return np.array(
        (x + (xx * weights).sum() / total, y + (yy * weights).sum() / total)
    )


def feature_color(hsv: Array, label: str) -> Array:
    hue, sat, val = hsv.transpose(2, 0, 1).astype(float)
    center, width, sat_min = HSV[label]
    delta = np.abs((hue - center + 90) % 180 - 90)
    return ((delta < width) & (sat > sat_min) & (val > 75)).astype(np.float32)


def rod_line(hsv: Array, color: str, approximate: Array) -> tuple[Array, Array]:
    a, b = approximate
    along = normalize(b - a)
    perp = np.array((-along[1], along[0]))
    half = 55 if color in {"red", "blue"} else 15
    offsets = np.linspace(-half, half, round(half * 8) + 1)
    mid = 0.5 * (a + b)
    t = np.linspace(-0.25, 0.25, 47)
    row = mid + t[:, None] * (b - a)
    positions = row[:, None, :] + offsets[None, :, None] * perp
    mask = feature_color(hsv, color)
    samples = cv2.remap(
        mask,
        positions[:, :, 0].astype(np.float32),
        positions[:, :, 1].astype(np.float32),
        cv2.INTER_LINEAR,
    )
    center_points = []
    for point, sample in zip(row, samples, strict=True):
        occupied = np.flatnonzero(sample > 0.55)
        if len(occupied) < 4 or occupied[0] < 3 or occupied[-1] > len(offsets) - 4:
            continue
        shift = (offsets[occupied[0]] + offsets[occupied[-1]]) / 2
        center_points.append(point + shift * perp)
    observations = np.array(center_points)
    if len(observations) < 12:
        raise ValueError(
            f"Too few actual centerline pixels on {color}: {len(observations)}"
        )
    vx, vy, cx, cy = cv2.fitLine(
        observations.astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01
    ).ravel()
    return np.array((-vy, vx, vy * cx - vx * cy)), observations


def fastener_marks(rgb: Array, seeds: Record, names: list[str]) -> Record:
    marks = {}
    for name in names:
        observations = {}
        for s in (-1, 1):
            for t in (-1, 1):
                key = f"{name}:rivet:{s}:{t}"
                marker = mark_rivet(rgb, np.array(seeds[key])) if key in seeds else None
                if marker is not None:
                    observations[(s, t)] = marker
        if len(observations) < 2:
            raise ValueError(f"Fewer than two visible pad fasteners for {name}")
        marks[name] = observations
    return marks


def measured_foot(p: Array, marks: Record, plane_z: float) -> tuple[Record, Record]:
    rectified = {
        name: {tag: on_plane(p, mark, plane_z) for tag, mark in rivets.items()}
        for name, rivets in marks.items()
    }
    half = []
    for rivets in rectified.values():
        for side in (-1, 1):
            corners = [rivets.get((side, end)) for end in (-1, 1)]
            if all(point is not None for point in corners):
                first, second = corners
                half.append(float((second[1] - first[1]) / 2))
    if len(half) < 3:
        raise ValueError("Too few full pad sides to estimate repeated pad size")
    core = np.array(half)
    if np.ptp(core) > 0.07:
        raise ValueError("The photographed pad repeats do not agree")
    median_depth = float(np.median(core))
    result = {}
    variation = {
        "raised_plane_m": plane_z,
        "image_measured_half_depth_m": median_depth,
        "complete_side_half_depths_m": half,
        "repeated_half_depth_band_m": [
            float(np.min(core)) - 0.003,
            float(np.max(core)) + 0.003,
        ],
    }
    for name, rivets in rectified.items():
        diagonals = []
        for end in (-1, 1):
            a, b = rivets.get((-1, end)), rivets.get((1, -end))
            if a is not None and b is not None:
                diagonals.append((a + b) / 2)
        if diagonals:
            center = np.mean(diagonals, axis=0)
            guard = np.max(np.abs(np.array(diagonals) - center), axis=0)
            result[name] = (center, guard, "opposite pad rivet midpoint")
            continue
        # The near apron label covers the near fasteners on two pads. Their
        # visible far face shares the same measured pad as the other supports.
        selected = [
            ((rivets[(-1, t)] + rivets[(1, t)]) / 2, t)
            for t in (-1, 1)
            if (-1, t) in rivets and (1, t) in rivets
        ]
        if len(selected) != 1:
            raise ValueError(f"Incomplete pad without an identifiable side: {name}")
        midpoint, side = selected[0]
        center = midpoint - np.array((0, side * median_depth))
        halfspread = max(
            abs(v - median_depth) for v in variation["repeated_half_depth_band_m"]
        )
        result[name] = (
            center,
            np.array((0, halfspread)),
            "same-photo measured repeated pad depth",
        )
    return result, variation


def rod_position(
    rgb: Array,
    hsv: Array,
    p: Array,
    seeds: Record,
    groups: Record,
    calibration: FloorBounds,
) -> tuple[Record, Record]:
    names = [endpoint for _, endpoints in groups.values() for endpoint in endpoints]
    marks = fastener_marks(rgb, seeds, names)
    out = {}
    provenance = {}
    axes = {}
    for bar, (color, endpoints) in groups.items():
        if any(name not in seeds for name in endpoints):
            raise ValueError(f"Required bar ends out of frame in {bar}")
        lines, samples = rod_line(
            hsv, color, np.array([seeds[name] for name in endpoints], float)
        )
        axes[bar] = lines @ p
        provenance[bar] = {
            "centerline_axis_pixels": samples.round(4).tolist(),
            "line_px": lines.tolist(),
        }

    nominal, repeat = measured_foot(p, marks, 0.019)
    plane_extremes = [measured_foot(p, marks, z)[0] for z in (0.010, 0.028)]
    for bar, (_, endpoints) in groups.items():
        tips = []
        for name in endpoints:
            xy, diagonal_guard, method = nominal[name]
            plane = axes[bar]
            z = -(np.dot(plane[:2], xy) + plane[3]) / plane[2]
            foot_px = project(p, np.r_[xy, 0.0])
            range_xy = np.array(calibration.ground_band(foot_px.tolist(), 1.65))
            range_xy += calibration.tile_origin[:, None]
            support_guard = np.max(np.abs(range_xy - xy[:, None]), axis=1)
            plane_guard = np.max(
                np.abs(np.array([variant[name][0] for variant in plane_extremes]) - xy),
                axis=0,
            )
            pad_guard = support_guard + plane_guard + diagonal_guard
            # The imaged centerline is a finite-width object. Its propagated
            # 2.0 px center mark and chart-ground effects are recorded separately.
            line_px = project(p, np.r_[xy, z])
            proj0 = project(p, np.r_[xy, z - 0.01])
            proj1 = project(p, np.r_[xy, z + 0.01])
            line = provenance[bar]["line_px"]
            gain = abs(np.dot(line[:2], proj1 - proj0)) / 0.02
            z_foot = float(np.sum(np.abs(plane[:2] / plane[2]) * pad_guard))
            z_photo = 2.0 / gain
            provenance[name] = {
                "fastener_centers_px": {
                    f"{key[0]}:{key[1]}": marker.tolist()
                    for key, marker in marks[name].items()
                },
                "center_method": method,
                "pad_plane_sensitivity_m": plane_guard.tolist(),
                "floor_homography_guard_m": support_guard.tolist(),
                "remaining_pad_asymmetry_guard_m": diagonal_guard.tolist(),
                "combined_flat_guard_m": pad_guard.tolist(),
                "vertical_from_pad_m": z_foot,
                "vertical_from_centerline_pixel_m": z_photo,
                "endpoint_projection_px": line_px.tolist(),
            }
            tips.append([float(xy[0]), float(xy[1]), float(z)])
        out[bar] = tips
    return out, provenance | {"repeated_pads": repeat}


def cap_height_checks(
    rgb: Array,
    p: Array,
    seeds: Record,
    endpoints: Record,
    provenance: Record,
) -> Record:
    checks = {}
    for bar, pairs in endpoints.items():
        checked = []
        for index, point in enumerate(pairs):
            label = f"{bar}:{index}"
            pixel = mark_rivet(rgb, np.array(seeds[f"{label}:cap"]), 6)
            if pixel is None:
                raise ValueError(f"No cap center visible for {label}")
            xy = np.array(point[:2])
            top, error = on_upright(p, pixel, xy)
            image_direction = (
                project(p, np.r_[xy, top + 0.01]) - project(p, np.r_[xy, top - 0.01])
            ) / 0.02
            fitting = []
            for dz in (0.010, 0.028):
                # Move the inferred source foot and eye projection together
                # under the same unknown raised contact-pad elevation.
                foot = project(p, np.r_[xy, 0.019])
                shifted = on_plane(p, foot, dz)
                fitting.append(on_upright(p, pixel, shifted)[0])
            pad_variation = max(abs(q - top) for q in fitting)
            pixel_gain = float(np.linalg.norm(image_direction))
            checked.append(
                {
                    "cap_center_px": pixel.tolist(),
                    "axial_cap_height_m": top,
                    "cap_to_rgb_shaft_axis_m": top - point[2],
                    "axis_residual_px": error,
                    "cap_pixel_gain_per_m": pixel_gain,
                    "coupled_pad_plane_height_guard_m": pad_variation,
                }
            )
        checks[bar] = checked
    s = [
        row["cap_to_rgb_shaft_axis_m"]
        for label, rows in checks.items()
        if label.endswith(":1")
        for row in rows
        if row["axis_residual_px"] < 1.4
    ]
    if len(s) < 3 or max(s) - min(s) > 0.075:
        raise ValueError(f"Far mounts do not support a common cap offset: {s}")
    shared = float(np.median(s))
    if not 0.125 < shared < 0.218:
        raise ValueError(f"Cap offset from actual shafts is implausible: {s}")
    for label, rows in checks.items():
        if label.endswith(":0"):
            suitable = [
                m
                for m in rows
                if m["cap_pixel_gain_per_m"] > 29 and m["axis_residual_px"] < 2.2
            ]
            if not suitable:
                raise ValueError(f"No conditioned axial endpoint for {label}")
            z = float(np.median([m["axial_cap_height_m"] - shared for m in suitable]))
            for index, point in enumerate(endpoints[label]):
                provenance[f"{label}:{index}"]["height_before_cap_transfer_m"] = point[
                    2
                ]
                point[2] = z
    return {
        "checks": checks,
        "far_mount_offsets_measured_m": s,
        "shared_same_view_offset_m": shared,
        "same_view_offset_spread_m": float(max(abs(x - shared) for x in s)),
    }


def dark_tick(gray: Array, guess: Array, half: int = 12) -> tuple[Array, float]:
    x, y = np.rint(guess).astype(int)
    patch = gray[y - half : y + half + 1, x - 5 : x + 6]
    if patch.shape != (2 * half + 1, 11):
        return guess, 0.0
    profile = np.median(patch, axis=1)
    shoulder = max(float(np.median(profile[:3])), float(np.median(profile[-3:])))
    darkness = np.maximum(0, shoulder - profile)
    peak = float(np.max(darkness))
    if peak < 25:
        return guess, peak
    weights = np.maximum(0, darkness - 0.50 * peak)
    center = y + np.dot(weights, np.arange(-half, half + 1)) / weights.sum()
    return np.array((float(x), center)), peak


def vertical_crosschecks(
    gray: Array,
    p: Array,
    seeds: Record,
    endpoints: Record,
) -> list[Record]:
    out = []
    for key, rows in endpoints.items():
        for index, point in enumerate(rows):
            stem = f"{key}:{index}:band:"
            for tick in range(2, int(point[2] * 2) + 1, 2):
                candidates = []
                for face, (dx, dy) in enumerate(
                    ((0, -0.045), (0, 0.045), (0.043, 0), (-0.043, 0))
                ):
                    name = f"{stem}{tick}:{face}"
                    if name not in seeds:
                        continue
                    mark, contrast = dark_tick(
                        gray, np.array(seeds[name], float), half=9
                    )
                    z, residual = on_upright(
                        p, mark, np.array((point[0] + dx, point[1] + dy))
                    )
                    if contrast > 30 and residual < 2.5 and abs(z - tick * 0.5) < 0.05:
                        candidates.append((contrast, name, mark, z, residual))
                if candidates:
                    contrast, name, mark, z, residual = max(
                        candidates, key=lambda row: row[0]
                    )
                    out.append(
                        {
                            "band": name,
                            "mark_px": mark.tolist(),
                            "expected_m": tick * 0.5,
                            "estimate_m": z,
                            "residual_px": residual,
                            "darkness": contrast,
                        }
                    )
    if len(out) < 2:
        raise ValueError(
            "Fewer than two repeated vertical bands confirm the fitted scale"
        )
    return out


def white_on_brass(rgb: Array, guess: Array) -> Array:
    x, y = np.rint(guess).astype(int)
    patch = rgb[y - 14 : y + 15, x - 14 : x + 15].astype(float)
    r, g, b = patch.transpose(2, 0, 1)
    yy, xx = np.mgrid[-14:15, -14:15]
    weights = (
        np.clip((b - 190) / 25, 0, 1)
        * ((r - b) < 32)
        * (r > 180)
        * ((xx**2 + yy**2) <= 14**2)
    )
    if np.sum(weights) < 12:
        raise ValueError("No readable white center on the brass mark")
    return np.array(
        (
            x + np.sum(xx * weights) / np.sum(weights),
            y + np.sum(yy * weights) / np.sum(weights),
        )
    )


def tick_front_center(gray: Array, guess: Array, half: int = 13) -> tuple[Array, float]:
    x, y = np.rint(guess).astype(int)
    profile = np.median(gray[y - half : y + half + 1, x - 5 : x + 6], axis=1)
    slopes = np.diff(profile)
    top = int(np.argmin(slopes[:half]))
    bottom = half + int(np.argmin(slopes[half:]))
    return np.array((float(x), y - half + 0.5 * (top + bottom + 1))), float(
        -slopes[top]
    )


def height_stand(rgb: Array, gray: Array, p: Array, seeds: Record) -> Record:
    notch = white_on_brass(rgb, np.array(seeds["notch"]))
    tick_marks = []
    for index in range(1, 5):
        z = index * 0.5
        mark, contrast = tick_front_center(
            gray, np.array(seeds[f"gauge:{index}"], float)
        )
        if contrast < 30:
            raise ValueError("Unreadable half-tile height tick")
        tick_marks.append((z, *mark))
    ticks = np.array(tick_marks)
    zs = ticks[:, 0]
    vs = ticks[:, 2]
    fit, residual, _, _ = np.linalg.lstsq(
        np.column_stack((zs, np.ones(4), -zs * vs)), vs, rcond=None
    )
    a, b, c = fit
    notch_z = float((b - notch[1]) / (c * notch[1] - a))
    tick_errors = (a * zs + b) / (c * zs + 1) - vs
    if max(abs(tick_errors)) > 0.85:
        raise ValueError(
            f"Tick cross-ratio fit exceeds one pixel {tick_errors}, {tick_marks}"
        )

    # These six centers are independently read from the visible checker frame.
    # Its horizontal outside edge, hinge and equally sized upright pane are on one face.
    checker = {
        "left": {"top": [862, 919], "base": [858, 1083], "run": [850, 1197]},
        "right": {"top": [1047, 926], "base": [1040, 1092], "run": [1065, 1211]},
    }
    square_rows = {}
    for edge, marks in checker.items():
        xy_base = on_plane(p, np.array(marks["base"]), 0.018)
        xy_run = on_plane(p, np.array(marks["run"]), 0.024)
        high, res = on_upright(p, np.array(marks["top"]), xy_base)
        square_rows[edge] = {
            "marks_px": marks,
            "foot_m": xy_base.tolist(),
            "run_m": float(np.linalg.norm(xy_run - xy_base)),
            "rise_m": high - 0.018,
            "vertical_residual_px": res,
        }
    if any(
        not (0.455 < mark["run_m"] < 0.545 and 0.455 < mark["rise_m"] < 0.545)
        for mark in square_rows.values()
    ):
        raise ValueError(
            f"Checker does not support the one-tile vertical scale: {square_rows}"
        )
    return {
        "brass_center_px": notch.tolist(),
        "height_m": notch_z,
        "wide_ticks_m_and_px": tick_marks,
        "wide_tick_residual_px": tick_errors.tolist(),
        "folding_square": square_rows,
    }


def photo_measure(path: Path, record: Record, role: int) -> Record:
    pixels = np.array(Image.open(path).convert("RGB"))
    gray = cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY).astype(float)
    seeds = record["locators_px"]
    xy, uv, quality = grid_marks(gray, seeds)
    h, inlier = fit_floor(xy, uv)
    accepted = np.column_stack((xy[inlier], uv[inlier], quality[inlier]))
    p, focal = extend_floor(h, (pixels.shape[1], pixels.shape[0]))
    error = np.array(
        [
            np.linalg.norm(project(h, x) - y)
            for x, y in zip(xy[inlier], uv[inlier], strict=True)
        ]
    )
    print(role, len(accepted), round(focal, 2), np.quantile(error, [0.5, 0.9, 1]))
    common = {
        "file": str(path),
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "floor_homography": h.tolist(),
        "pixel_derived_projection": p.tolist(),
        "focal_px": focal,
        "floor_joint_samples": accepted.round(5).tolist(),
        "floor_reprojection_px": np.quantile(error, [0.5, 0.9, 1]).tolist(),
    }
    if role in (1, 2, 4, 5):
        hsv = cv2.cvtColor(pixels, cv2.COLOR_RGB2HSV)
        chart = FloorBounds.fit(
            np.column_stack((uv[inlier], xy[inlier])).tolist(),
            [max(1.1, float(d) + 0.45) for d in error],
        )
        measured, edges = rod_position(pixels, hsv, p, seeds, record["groups"], chart)
        scale_checks = vertical_crosschecks(gray, p, seeds, measured)
        cap = (
            cap_height_checks(pixels, p, seeds, measured, edges)
            if role in (4, 5)
            else {}
        )
        return common | {
            "endpoints_m": measured,
            "pixel_witnesses": edges,
            "vertical_scale_checks": scale_checks,
            "cap_transfer": cap,
        }
    return common | {"height_stand": height_stand(pixels, gray, p, seeds)}


def main() -> None:
    from argparse import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument("pool", type=Path)
    parser.add_argument("locators", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    locators = loads(args.locators.read_text())
    photos = {
        f"{r:02d}": photo_measure(
            args.pool / "base" / f"{r:02d}.png", locators[f"{r:02d}"], r
        )
        for r in range(1, 6)
    }
    args.output.write_text(dumps(photos, indent=2) + "\n")


if __name__ == "__main__":
    main()
