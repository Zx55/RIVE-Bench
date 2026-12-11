"""Read the five source observations from native RGB edges and material transitions."""

from math import asin, atan2, ceil, degrees, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.geometry import Record


def pixels(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        if im.mode != "RGB":
            raise ValueError("The camera packet must contain native RGB originals.")
        return np.asarray(im).astype(float)


def sample(rgb: np.ndarray, points: np.ndarray) -> np.ndarray:
    xy = np.floor(points).astype(int)
    return rgb[xy[..., 1], xy[..., 0]]


def patch(rgb: np.ndarray, p: np.ndarray, r: int) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.floor(p).astype(int)
    yy, xx = np.mgrid[y - r : y + r + 1, x - r : x + r + 1]
    xy = np.stack([xx + 0.5, yy + 0.5], axis=-1)
    return xy, rgb[yy, xx]


def norm(x: np.ndarray) -> float:
    return float(np.linalg.norm(x))


def box(v: float, allowance: float) -> list[int]:
    return [floor(v - allowance), ceil(v + allowance)]


def center(rgb: np.ndarray, p: np.ndarray, kind: str) -> tuple[np.ndarray, np.ndarray]:
    xy, vals = patch(rgb, p, 18 if kind == "gold" else 5)
    if kind == "gold":
        use = (vals[..., 0] - vals[..., 2] > 32) & (vals[..., 0] > 92)
    else:
        score = vals.mean(axis=2)
        cx = score[4:7, 4:7].mean()
        use = (score < cx + 11) & (np.linalg.norm(xy - p, axis=2) < 5.4)
    pts = xy[use]
    if len(pts) < 10:
        raise ValueError(f"Could not locate the physical {kind} datum at {p}.")
    pos = (pts.min(axis=0) + pts.max(axis=0)) / 2
    if norm(pos - p) > 4.0:
        raise ValueError(
            f"The decoded {kind} datums drifted outside their search patch."
        )
    return pos, pts


def runs(mask: np.ndarray) -> list[np.ndarray]:
    return [
        v
        for v in np.split(
            np.flatnonzero(mask), np.flatnonzero(np.diff(np.flatnonzero(mask)) > 1) + 1
        )
        if len(v)
    ]


def circular_runs(mask: np.ndarray) -> list[np.ndarray]:
    turn = int(np.argmin(mask))
    return [(group + turn) % len(mask) for group in runs(np.roll(mask, -turn))]


def pitch(rgb: np.ndarray, marks: Record, uncertainty: int) -> Record:
    source = np.asarray(marks["ruler_xyz"])
    a, b = (center(rgb, p, "dark")[0] for p in source)
    unit = (b - a) / norm(b - a)
    towards_wax = np.array([unit[1], -unit[0]])
    rois = np.asarray(marks["wax_valleys_xyz"])
    # The receipt supplies a local piece of the photographed cut, not a
    # spacing or a count. Sweep a line across the rest of the open wax edge.
    start = rois[0] - 25 * unit + 13 * towards_wax
    count = ceil(norm(b - a) * 1.013)
    line = start + unit * np.arange(count)[:, None]
    vals = sample(rgb, line)
    luma = vals.mean(axis=1)
    toggle = luma < 130
    valleys = [
        float(np.mean(g))
        for g in runs(toggle)
        if 4 <= len(g) <= 35 and 0 < g[0] < g[-1] < count - 1
    ]
    if len(valleys) < 5 or np.ptp(np.diff(valleys)) > 7:
        raise ValueError(
            f"The photographed wax edge has no uniform valley family: {valleys}."
        )
    repeat = len(valleys) - 1
    span = valleys[-1] - valleys[0]
    scale = norm(b - a)
    lo = 500 * (span - 2 * uncertainty) / (repeat * (scale + 2 * uncertainty))
    hi = 500 * (span + 2 * uncertainty) / (repeat * (scale - 2 * uncertainty))
    return {
        "pitch_mm": [floor(lo), ceil(hi)],
        "measurement_mm": span * 500 / (repeat * scale),
        "valley_centers_px": (start + np.asarray(valleys)[:, None] * unit).tolist(),
        "rule_endpoints_px": [a.tolist(), b.tolist()],
        "scan_start_px": start.tolist(),
        "scan_end_px": line[-1].tolist(),
    }


def count_grooves(rgb: np.ndarray, marks: Record) -> Record:
    upper = np.asarray(marks["bore_ring_xyz"])
    floor_ring = np.asarray(marks["floor_ring_xyz"])
    thresholds = (87, 105, 123)
    observed = []
    for weight in (0.15, 0.60):
        points = weight * upper + (1 - weight) * floor_ring
        vals = sample(rgb, points)
        for edge in thresholds:
            intervals = circular_runs(vals[:, 0] < edge)
            if any(not 5 <= len(row) <= 23 for row in intervals):
                raise ValueError(
                    f"Machined mouth sweep produced incomplete recesses: {list(map(len, intervals))}."
                )
            observed.append([row.tolist() for row in intervals])
    counts = {len(rows) for rows in observed}
    if len(counts) != 1 or not 1 <= len(observed[0]) <= 4:
        raise ValueError(
            "The fixed-brass edge lacks countable disjoint groove openings."
        )
    return {
        "starts": len(observed[0]),
        "opening_samples_deg": observed,
        "red_channel_thresholds": list(thresholds),
        "ring_has_visible_floor_and_both_shoulders": True,
    }


def delta(first: float, second: float) -> float:
    return (first - second + 180) % 360 - 180


def index_of(p: np.ndarray, points: np.ndarray) -> int:
    return int(np.argmin(np.linalg.norm(points - p, axis=1)))


def angular_pos(p: np.ndarray, phase_origin: np.ndarray, ring0: np.ndarray) -> float:
    a, b = p - phase_origin, ring0 - phase_origin
    return degrees(atan2(a[0] * b[1] - a[1] * b[0], np.dot(a, b))) % 360


def color_group(
    values: np.ndarray, target: np.ndarray, other: np.ndarray
) -> np.ndarray:
    return np.linalg.norm(values - target, axis=-1) < np.linalg.norm(
        values - other, axis=-1
    )


def arrow_sense(rgb: np.ndarray, ring: np.ndarray, hub: np.ndarray) -> Record:
    vals = sample(rgb, ring)
    parts = [r for r in circular_runs(vals.mean(axis=1) < 84) if 25 < len(r) < 70]
    if len(parts) != 1:
        raise ValueError("The black arrow must trace one distinct continuous arc.")
    arc = parts[0]
    widths = []
    for group in (arc[3:8], arc[-8:-3]):
        radial = ring[group] - hub
        units = radial / np.linalg.norm(radial, axis=1)[:, None]
        points = (
            ring[group][:, None, :]
            + units[:, None, :] * np.arange(-30, 31)[None, :, None]
        )
        dark = sample(rgb, points).mean(axis=2) < 84
        widths.append(int(np.max(dark.sum(axis=1))))
    if abs(widths[0] - widths[1]) < 8:
        raise ValueError(
            f"The thick arrowhead failed to distinguish direction: {widths}."
        )
    return {
        "clockwise": widths[0] > widths[1],
        "arrow_end_widths_px": widths,
        "arrow_end_angles_deg_ccw": [int(arc[0]), int(arc[-1])],
    }


def sectors(rgb: np.ndarray, marks: Record, uncertainty: int) -> Record:
    hub = np.array(marks["hub_xyz"])
    roller, gold = center(rgb, np.array(marks["roller_xyz"]), "gold")
    ring = np.asarray(marks["sector_ring_xyz"])
    direction = arrow_sense(rgb, np.asarray(marks["arrow_ring_xyz"]), hub)
    start = angular_pos(roller, hub, ring[0])
    swing = norm(roller - hub)
    roller_radius_hi = float(np.ptp(gold[:, 0]) / 2 + uncertainty)
    angular_skirt = degrees(asin(roller_radius_hi / (swing - uncertainty - 1)))
    if angular_skirt >= 2:
        raise ValueError("The physical roller requires a larger angular skirt.")
    color_rings = sample(rgb, ring)
    checks = {}
    for label, source in marks["tabs"].items():
        approx = np.asarray(source["sector_xyz"])
        seed = hub + (approx[2] - hub) / norm(approx[2] - hub) * norm(ring[0] - hub)
        j = index_of(seed, ring)
        track = (np.arange(-19, 20) + j) % 360
        color = np.median(color_rings[(j + np.arange(-2, 3)) % 360], axis=0)
        field = np.mean(color_rings[track[[1, -2]]], axis=0)
        if norm(color - field) < 9:
            raise ValueError(
                f"{label} has no distinguishable stop material: {color} vs {field}."
            )
        groups = runs(color_group(color_rings[track], color, field))
        stripe = next((g for g in groups if 19 in g), None)
        if stripe is None or not 8 < len(stripe) < 25:
            raise ValueError(f"{label} has no bounded sector at the roller path.")
        mid = track[stripe[0]] + (len(stripe) - 1) / 2
        half = len(stripe) / 2
        angle = delta(mid, start)
        angle *= -1 if direction["clockwise"] else 1
        radial = (ring[round(mid) % 360] - hub) / norm(ring[0] - hub)
        distances = np.arange(swing - 34, swing + 56)
        colors = sample(rgb, hub + radial * distances[:, None])
        outer_field = np.median(colors[-7:], axis=0)
        switch = int(np.argmin(np.abs(distances - swing)))
        radial_mask = color_group(colors, color, field)
        radial_mask[switch:] = color_group(colors[switch:], color, outer_field)
        span = next((g for g in runs(radial_mask) if switch in g), None)
        if span is None or not 30 < len(span) < 74:
            raise ValueError(f"The finite {label} tab footprint is unresolved.")
        angle_tol = 0.6 + degrees(atan2(uncertainty + 1, swing))
        checks[label] = {
            "angle_deg": box(angle, angle_tol),
            "halfspan_deg": box(half, angle_tol),
            "radial_inner_px": box(float(distances[span[0]] - 0.5), uncertainty + 1),
            "radial_outer_px": box(float(distances[span[-1]] + 0.5), uncertainty + 1),
            "measured_center_relative_deg": float(angle),
            "measured_halfspan_deg": float(half),
        }
    return {
        **direction,
        "roller_center_px": roller.tolist(),
        "hub_px": hub.tolist(),
        "start_azimuth_deg_ccw": start,
        "angular_skirt_deg": angular_skirt,
        "swing_px": box(swing, uncertainty + 1),
        "tabs": checks,
    }


def heights(rgb: np.ndarray, marks: Record, uncertainty: int) -> Record:
    a, b = (center(rgb, np.array(q), "dark")[0] for q in marks["ruler_xyz"])
    parked, gold = center(rgb, np.array(marks["roller_xyz"]), "gold")
    scale = float(a[1] - b[1])
    if scale < 200 or abs(parked[1] - a[1]) > 3:
        raise ValueError(
            f"The ruler zero must register the parked sphere's center: {scale} {parked[1] - a[1]}."
        )
    low_scale = 150 / (scale + 2 * uncertainty)
    high_scale = 150 / (scale - 2 * uncertainty)
    dia = float(np.ptp(gold[:, 1]) + 1)
    r_band = [
        floor((dia - 2 * uncertainty) / 2 * low_scale),
        ceil((dia + 2 * uncertainty) / 2 * high_scale),
    ]
    checks = {}
    for label, source in marks["tabs"].items():
        q = np.array(source["edges_xyz"])
        m = q.mean(axis=0)
        yy = np.arange(floor(q[1, 1]) - 10, ceil(q[0, 1]) + 11)
        xx = np.arange(floor(m[0]) - 7, floor(m[0]) + 8)
        vals = rgb[np.ix_(yy, xx)].mean(axis=1)
        ref = np.median(vals[abs(yy - m[1]) < 5], axis=0)
        lower, upper = np.median(vals[-8:], axis=0), np.median(vals[:8], axis=0)
        is_rim = color_group(vals, ref, upper)
        is_rim[yy > m[1]] = color_group(vals[yy > m[1]], ref, lower)
        core = next((g for g in runs(is_rim) if abs(yy[g].mean() - m[1]) < 4), None)
        if core is None or len(core) < 18 or core[0] == 0 or core[-1] == len(yy) - 1:
            raise ValueError(f"The height of {label} is unresolved in the image.")
        heights_px = [parked[1] - yy[core[-1]] - 1, parked[1] - yy[core[0]]]
        bands = []
        for h in heights_px:
            corners = [
                s * (h + d)
                for s in (low_scale, high_scale)
                for d in (-2 * uncertainty, 2 * uncertainty)
            ]
            bands.append([floor(min(corners)), ceil(max(corners))])
        checks[label] = {
            "bottom_mm": bands[0],
            "top_mm": bands[1],
            "detected_edges_y_px": [int(yy[core[-1]] + 1), int(yy[core[0]])],
            "nominal_measured_height_mm": [h * 150 / scale for h in heights_px],
        }
    return {
        "rule_endpoints_px": [a.tolist(), b.tolist()],
        "roller_center_px": parked.tolist(),
        "roller_radius_mm": r_band,
        "tabs": checks,
    }


def read_packet(
    paths: dict[int, Path], provenance: dict[int, Record], uncertainty: int
) -> Record:
    rows = {}
    for i, decoder in {
        1: pitch,
        2: count_grooves,
        3: sectors,
        4: heights,
        5: heights,
    }.items():
        rgb, probes = pixels(paths[i]), provenance[i]["witness_pixels"]
        if i == 2:
            rows[i] = decoder(rgb, probes)
        else:
            rows[i] = decoder(rgb, probes, uncertainty)
    return {
        "wax": rows[1],
        "end": rows[2],
        "plan": rows[3],
        "elevation_ab": rows[4],
        "elevation_cd": rows[5],
    }
