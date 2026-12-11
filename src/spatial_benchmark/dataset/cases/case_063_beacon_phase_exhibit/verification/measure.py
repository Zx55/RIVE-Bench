"""Read phase, stroke and red-drive sign from the photographed exhibit."""

from hashlib import sha256
from itertools import product
from math import atan2, ceil, degrees, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

CARDINAL = np.array(((0.0, 1.0), (1.0, 0.0), (0.0, -1.0), (-1.0, 0.0)))


def equations(uv: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    cc = []
    for (x, y), (u, v) in zip(CARDINAL, uv, strict=True):
        rows.extend(
            ((u, v, 1, 0, 0, 0, -x * u, -x * v), (0, 0, 0, u, v, 1, -y * u, -y * v))
        )
        cc.extend((x, y))
    return np.array(rows), np.array(cc)


class Rectification:
    def __init__(self, pixels: list[list[float]], tolerance: float) -> None:
        p = np.array(pixels)
        self.center = p.mean(axis=0)
        self.axes = np.ptp(p, axis=0) / 2
        uv = (p - self.center) / self.axes
        a, b = equations(uv)
        ainv = np.linalg.inv(a)
        self.h = ainv @ b
        # The data-dependent inverse fit is affine in each landmark coordinate.
        perturbs = []
        for i in range(4):
            for axis in range(2):
                dp = uv.copy()
                dp[i, axis] += 1
                e, _ = equations(dp)
                perturbs.append(ainv @ (e - a) * (tolerance / self.axes[axis]))
        e = np.array(perturbs)
        self.first = e @ self.h
        m = np.abs(e).sum(axis=0)
        self.error_contraction = float(max(m.sum(axis=1)))
        if self.error_contraction >= 0.15:
            raise ValueError(
                "Forecourt photograph does not support a stable common chart."
            )
        r = np.abs(self.first).sum(axis=0)
        self.error = np.linalg.solve(np.eye(8) - m, r) + 1e-9
        self.remainder = m @ self.error
        self.condition = float(np.linalg.cond(a))

    def bounded(self, point: list[float], radius: list[float]) -> Record:
        uv = (np.array(point) - self.center) / self.axes
        pu, pv = np.array(radius) / self.axes
        x, y = uv
        denominator = np.array((0, 0, 0, 0, 0, 0, x, y))
        den = 1 + denominator @ self.h

        def spread(c: np.ndarray, cu: np.ndarray, cv: np.ndarray) -> float:
            return float(
                np.abs(self.first @ c).sum()
                + np.abs(c) @ self.remainder
                + pu * (abs(cu @ self.h) + np.abs(cu) @ self.error)
                + pv * (abs(cv @ self.h) + np.abs(cv) @ self.error)
                + 1e-8
            )

        du = np.eye(8)[6]
        dv = np.eye(8)[7]
        low_den = den - spread(denominator, du, dv)
        if low_den <= 0:
            raise ValueError(
                "A landmark ray can pass through the reference plane at infinity."
            )
        coords = []
        bounds = []
        for k in (0, 1):
            n = np.zeros(8)
            n[k * 3 : k * 3 + 3] = (x, y, 1)
            est = float(n @ self.h / den)
            tol = (
                spread(
                    n - est * denominator,
                    np.eye(8)[k * 3] - est * du,
                    np.eye(8)[k * 3 + 1] - est * dv,
                )
                / low_den
            )
            coords.append(est)
            bounds.append((est - tol, est + tol))
        return {
            "center": coords,
            "bounds": bounds,
            "positive_denominator_lower": float(low_den),
        }


def rgb_bilinear(im: np.ndarray, points: np.ndarray) -> np.ndarray:
    p = np.floor(points).astype(int)
    f = points - p
    x, y = p[:, 0], p[:, 1]
    return (
        im[y, x] * (1 - f[:, 0, None]) * (1 - f[:, 1, None])
        + im[y, x + 1] * f[:, 0, None] * (1 - f[:, 1, None])
        + im[y + 1, x] * (1 - f[:, 0, None]) * f[:, 1, None]
        + im[y + 1, x + 1] * f[:, 0, None] * f[:, 1, None]
    )


def mask_color(rgb: np.ndarray, name: str) -> np.ndarray:
    r, g, b = np.moveaxis(rgb, -1, 0).astype(float)
    if name == "red":
        return (r - g > 36) & (r - b > 42) & (r > 115)
    if name == "cream":
        return (r > 162) & (g > 154) & (r - g < 25) & (g - b < 42)
    if name == "gold":
        return (r > 151) & (r - g > 16) & (g - b > 22)
    raise ValueError(name)


def pivot_region(
    im: np.ndarray, point: list[float], radius: float, kind: str
) -> list[float]:
    px, y = point
    x0, y0 = round(px - radius), round(y - radius)
    x1, y1 = round(px + radius) + 1, round(y + radius) + 1
    yy, xx = np.mgrid[y0:y1, x0:x1]
    rgb = im[y0:y1, x0:x1]
    near = (xx - px) ** 2 + (yy - y) ** 2 <= radius**2
    if kind == "bolt":
        lum = rgb.mean(axis=2)
        values = lum[near]
        hit = near & (lum <= np.quantile(values, 0.24))
    else:
        hit = near & mask_color(rgb, kind)
    if np.count_nonzero(hit) < 3:
        raise ValueError(f"Visible {kind} marker is unreadable in {point}.")
    found = [float(xx[hit].mean()), float(yy[hit].mean())]
    if np.linalg.norm(np.array(found) - point) > radius * 0.74:
        raise ValueError(f"Unexpected {kind} marker centroid at {point}.")
    return found


def difference_angle(a: float, b: float) -> float:
    return (a - b + 180) % 360 - 180


def calibrated_direction(
    chart: Rectification, tail: list[float], head: list[float], localization: float
) -> Record:
    boxes = [chart.bounded(p, [localization, localization]) for p in (tail, head)]
    orig, end = (np.array(x["center"]) for x in boxes)
    vector = end - orig
    mid = degrees(atan2(vector[0], vector[1])) % 360
    left, right = (x["bounds"] for x in boxes)
    dx = (right[0][0] - left[0][1], right[0][1] - left[0][0])
    dy = (right[1][0] - left[1][1], right[1][1] - left[1][0])
    if dx[0] <= 0 <= dx[1] and dy[0] <= 0 <= dy[1]:
        raise ValueError("Direction enclosure reaches a zero-length observation.")
    deviations = [
        difference_angle(degrees(atan2(x, y)), mid) for x, y in product(dx, dy)
    ]
    return {
        "center": mid,
        "error": max(abs(v) for v in deviations),
        "endpoints": [tail, head],
        "denominator_lower": min(float(x["positive_denominator_lower"]) for x in boxes),
    }


def direction_samples(
    im: np.ndarray, center: list[float], tip: list[float], hue: str
) -> tuple[list[float], list[float]]:
    a = np.array(center)
    arm = np.array(tip) - a
    length = np.linalg.norm(arm)
    side = np.array((-arm[1], arm[0])) / length
    s = np.linspace(-length * 0.126, length * 0.126, 99)
    groups = []
    for limits in ((0.20, 0.28), (0.64, 0.72)):
        samples = []
        for part in np.linspace(*limits, 8):
            pivot = a + part * arm
            px = pivot + s[:, None] * side
            mask = mask_color(rgb_bilinear(im, px), hue)
            transitions = np.flatnonzero(np.diff(np.r_[False, mask, False]))
            segments = [
                (u, v)
                for u, v in zip(transitions[::2], transitions[1::2], strict=True)
                if 0.029 * length < s[v - 1] - s[u] < 0.175 * length
            ]
            if segments:
                u, v = min(segments, key=lambda uv: abs((s[uv[0]] + s[uv[1] - 1]) / 2))
                location = (s[u] + s[v - 1]) / 2
                if abs(location) < length * 0.075:
                    samples.append(pivot + side * location)
        if len(samples) < 6:
            raise ValueError(
                f"Insufficient detected {hue} shaft edges near {center}, {tip}."
            )
        groups.append(np.median(np.stack(samples), axis=0).tolist())
    return groups[0], groups[1]


def mark_bounds(angle: float, error: float) -> list[int]:
    if not 0 < angle - error < angle + error < 360:
        raise ValueError("Measured phase enclosure reaches a full-turn boundary.")
    return [floor((angle - error) * 1000), ceil((angle + error) * 1000)]


def drive_signature(im: np.ndarray, variants: Record, scale: float) -> Record:
    def working_samples(native: list, radius: float) -> np.ndarray:
        p = (np.asarray(native) + 0.5) * scale - 0.5
        offset = np.array(
            [
                (x, y)
                for x in np.arange(-radius, radius + 0.4, 0.8)
                for y in np.arange(-radius, radius + 0.4, 0.8)
                if x * x + y * y <= radius * radius
            ]
        )
        expanded = p[:, None, :] + offset[None, :, :]
        rgb = rgb_bilinear(im, expanded.reshape(-1, 2)).reshape(len(p), len(offset), 3)
        r, g, b = np.moveaxis(rgb.astype(float), -1, 0)
        return ((r - g > 11) & (r - b > 31) & (r > 130)).any(axis=1)

    hoop = {
        k: float(working_samples(v["rim"], max(1.2, 2.5 * scale)).mean())
        for k, v in variants.items()
    }
    magnitude = max(hoop, key=hoop.get)
    if hoop[magnitude] < 0.45 or abs(hoop["1"] - hoop["2"]) < 0.22:
        raise ValueError(f"Pulley diameter ratio is visually unresolved: {hoop}.")
    trace = {}
    for kind, lines in variants[magnitude]["belt"].items():
        supports = []
        for p, q in lines:
            a, b = np.array(p), np.array(q)
            v = b - a
            norm = np.array((v[1], -v[0])) / np.linalg.norm(v)
            # Midrun profile, away from the wrapped arcs and pointer centers.
            samples = a + np.linspace(0.18, 0.76, 38)[:, None] * v
            ribbon = (
                samples[:, None, :] + np.linspace(-7.0, 7.0, 11)[None, :, None] * norm
            )
            warm = working_samples(
                ribbon.reshape(-1, 2).tolist(), max(1.1, 1.85 * scale)
            ).reshape(38, 11)
            supports.append(float(warm.any(axis=1).mean()))
        trace[kind] = supports
    kind = max(trace, key=lambda tag: min(trace[tag]))
    alt = "open" if kind == "crossed" else "crossed"
    if min(trace[kind]) < 0.57 or min(trace[kind]) - min(trace[alt]) < 0.22:
        raise ValueError(f"Crossed and open traces are unresolved: {trace}.")
    return {
        "rate": int(magnitude) * (-1 if kind == "crossed" else 1),
        "tested_colored_rim_supports": hoop,
        "tested_paired_trace_supports": trace,
    }


def measure(path: Path, marks: Record, role: int, width: int | None = None) -> Record:
    with Image.open(path) as original:
        photo = original.convert("RGB")
    measured_width = width or photo.width
    scale = measured_width / photo.width
    if width is not None:
        photo = photo.resize(
            (width, round(photo.height * scale)), Image.Resampling.LANCZOS
        )
    im = np.asarray(photo)
    u = {
        k: [(p + 0.5) * scale - 0.5 for p in value]
        for k, value in marks["points"].items()
    }
    data = {
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "decoded_reading_sha256": sha256(im.tobytes()).hexdigest(),
        "size": [photo.width, photo.height],
        "role": role,
    }
    if role == 1:
        chart = Rectification(
            [
                pivot_region(im, u[f"crank_axis_{i}"], max(2.3, 4.7 * scale), "bolt")
                for i in range(4)
            ],
            0.80,
        )
        axes = np.array((chart.h[0:2], chart.h[3:5]))
        pivot = (
            chart.center + chart.axes * np.linalg.solve(axes, -chart.h[[2, 5]])
        ).tolist()
        a = pivot_region(im, u["crank_start"], max(4, 11 * scale), "cream")
        b = pivot_region(im, u["crank_stop"], max(4, 11 * scale), "cream")
        first = calibrated_direction(chart, pivot, a, 1.1)
        last = calibrated_direction(chart, pivot, b, 1.1)
        sweep = (last["center"] - first["center"]) % 360
        guard = first["error"] + last["error"] + 1.8
        return data | {
            "sweep_mdeg": mark_bounds(sweep, guard),
            "sweep_center_deg": sweep,
            "stroke_guards_deg": guard,
            "start": first,
            "stop": last,
            "chart_contraction": chart.error_contraction,
        }
    if role in (2, 3):
        dials = {}
        for label, drive in marks["drives"].items():
            chart = Rectification(
                [
                    pivot_region(
                        im, u[f"{label}_axis_{i}"], max(2.2, 4.3 * scale), "bolt"
                    )
                    for i in range(4)
                ],
                0.82,
            )
            directions = {}
            for suffix, hue in (("red", "red"), ("ivory", "cream")):
                a, b = direction_samples(
                    im, u[label + "_center"], u[label + "_" + suffix], hue
                )
                directions[suffix] = calibrated_direction(chart, a, b, 0.77)
            lead = (directions["red"]["center"] - directions["ivory"]["center"]) % 360
            error = directions["red"]["error"] + directions["ivory"]["error"] + 0.55
            signature = drive_signature(im, drive, scale)
            dials[label] = {
                "red_ahead_mdeg": mark_bounds(lead, error),
                "red_ahead_center_deg": lead,
                "lead_error_deg": error,
                "directions": directions,
                "drive_rate": signature["rate"],
                "drive_reading": signature,
                "chart_contraction": chart.error_contraction,
            }
        return data | {"dials": dials}
    if role == 4:
        changes = {}
        for which, hue in (("red", "red"), ("input", "gold")):
            home = pivot_region(im, u[which + "_home"], max(3, 7 * scale), "cream")
            pulse = pivot_region(im, u[which + "_pulse"], max(4, 10 * scale), hue)
            center = pivot_region(im, u[which + "_center"], max(3, 8 * scale), "gold")
            vec = [np.array(p) - center for p in (home, pulse)]
            angle = [degrees(atan2(v[0], -v[1])) for v in vec]
            turn = difference_angle(angle[1], angle[0])
            if not 15 < abs(turn) < 45:
                raise ValueError("The red or gold short-jog direction is unclear.")
            changes[which] = {
                "center": center,
                "fixed_witness": home,
                "actual_pulse": pulse,
                "apparent_turn_deg": turn,
            }
        if changes["input"]["apparent_turn_deg"] < 15:
            raise ValueError(
                "The test direction is inconsistent with the pictured input."
            )
        return data | {
            "red_rate": 1 if changes["red"]["apparent_turn_deg"] > 0 else -1,
            "test_disk_witnesses": changes,
        }
    return data | {
        "context": "Independent wind repeater with its own spindle and rising conduit"
    }
