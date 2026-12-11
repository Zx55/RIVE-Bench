"""Recover shared horizontal charts, shadow displacement, and occupied stop from RGB."""

from hashlib import sha256
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_069_nursery_shade_fraction.model import (
    REFERENCE,
)


def equations(uv: np.ndarray, physical: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    cc = []
    for (x, y), (u, v) in zip(physical, uv, strict=True):
        rows.extend(
            ((u, v, 1, 0, 0, 0, -x * u, -x * v), (0, 0, 0, u, v, 1, -y * u, -y * v))
        )
        cc.extend((x, y))
    return np.array(rows), np.array(cc)


class Rectification:
    def __init__(
        self, pixels: list[list[float]], physical: list | tuple, tolerance: float
    ) -> None:
        p = np.array(pixels)
        self.center = p.mean(axis=0)
        self.axes = np.ptp(p, axis=0) / 2
        uv = (p - self.center) / self.axes
        ground = np.array(physical)
        self.world_center = ground.mean(axis=0)
        self.world_scale = np.ptp(ground, axis=0) / 2
        world = (ground - self.world_center) / self.world_scale
        a, b = equations(uv, world)
        ainv = np.linalg.inv(a)
        self.h = ainv @ b
        # The data-dependent inverse fit is affine in each landmark coordinate.
        perturbs = []
        for i in range(4):
            for axis in range(2):
                dp = uv.copy()
                dp[i, axis] += 1
                e, _ = equations(dp, world)
                perturbs.append(ainv @ (e - a) * (tolerance / self.axes[axis]))
        e = np.array(perturbs)
        self.first = e @ self.h
        m = np.abs(e).sum(axis=0)
        self.error_contraction = float(max(m.sum(axis=1)))
        if self.error_contraction >= 0.15:
            raise ValueError(
                "Nursery photograph does not support a stable common chart."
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
            value = est * self.world_scale[k] + self.world_center[k]
            radius = tol * self.world_scale[k] + 0.0028
            coords.append(value)
            bounds.append((value - radius, value + radius))
        return {
            "center": coords,
            "bounds": bounds,
            "positive_denominator_lower": float(low_den),
        }


def shade(array: np.ndarray, kind: str) -> np.ndarray:
    r, g, b = np.moveaxis(array.astype(np.int16), -1, 0)
    if kind == "blue":
        return (b - r > 47) & (g - r > 33)
    if kind == "yellow":
        return (r - b > 42) & (g - b > 38) & (r - g < 45) & (r > 100)
    if kind == "orange":
        return (r - g > 48) & (g - b > 35) & (r > 110)
    if kind == "green":
        return (g - r > 28) & (g - b > 13) & (g > 72)
    if kind == "rust":
        return (r - g > 39) & (g - b > 8) & (r > 97)
    if kind == "cream":
        return (
            (r > 121)
            & (g > 112)
            & (r - g < 34)
            & (g - b > 2)
            & (r - b > 5)
            & (r - b < 70)
        )
    if kind == "bronze":
        return (r - g > 21) & (g - b > 14) & (r - b > 43)
    raise ValueError(kind)


def region(
    im: np.ndarray, point: list[float], size: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x, y = point
    x0 = max(0, floor(x - size))
    y0 = max(0, floor(y - size))
    x1 = min(im.shape[1], ceil(x + size) + 1)
    y1 = min(im.shape[0], ceil(y + size) + 1)
    xx, yy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    return im[y0:y1, x0:x1], xx, yy


def marker(
    im: np.ndarray, point: list[float], radius: float, border: str, filled: bool = False
) -> list[float]:
    rgb, x, y = region(im, point, radius)
    color = shade(rgb, border) & ((x - point[0]) ** 2 + (y - point[1]) ** 2 < radius**2)
    count = np.count_nonzero(color)
    if count < 3:
        raise ValueError(
            f"Visible {border} datum separated from location search {point}."
        )
    if filled:
        return [float(x[color].mean()), float(y[color].mean())]
    # The bright center is bounded by the visible colored rim. Unknown slab
    # texture outside the rim is excluded even if it is also light.
    inset = shade(rgb, "cream")
    xr, yr = x[color], y[color]
    mask = (
        inset
        & (x >= xr.min() - 1)
        & (x <= xr.max() + 1)
        & (y >= yr.min() - 2)
        & (y <= yr.max() + 1)
    )
    mask &= (x - point[0]) ** 2 + (y - point[1]) ** 2 < (radius * 0.42) ** 2
    if np.count_nonzero(mask) < 2:
        raise ValueError(f"No interior center in {border} rim near {point}.")
    return [float(x[mask].mean()), float(y[mask].mean())]


def mmbox(bounds: list | tuple) -> list[list[int]]:
    return [[floor(lo * 1000), ceil(hi * 1000)] for lo, hi in bounds]


def rectified_chart(
    im: np.ndarray, seeds: Record, scale: float, spread: float, role: int
) -> tuple[list[list[float]], Rectification]:
    chart = [
        marker(
            im,
            seeds[f"chart{i}"],
            12.5 * scale + 2,
            "yellow" if i in (0, 3) else "blue",
        )
        for i in range(4)
    ]
    return chart, Rectification(chart, REFERENCE[role], spread)


def shadow_tip(im: np.ndarray, foot: list, seed: list, scale: float) -> Record:
    """Read the round terminal cap as crests of the actual dark silhouette.

    The camera seed limits the searched paving patch and defines a coarse forward
    direction. The inferred terminal position is a function of RGB pixels.
    """
    patch, x, y = region(im, seed, 29 * scale + 4)
    lum = patch.mean(axis=2)
    cutoff = np.percentile(lum, 81) * 0.69
    delta = np.array(seed) - foot
    unit = delta / np.linalg.norm(delta)
    across = np.array((-unit[1], unit[0]))
    along = (x - seed[0]) * unit[0] + (y - seed[1]) * unit[1]
    cross = (x - seed[0]) * across[0] + (y - seed[1]) * across[1]
    dark = (
        (lum < cutoff) & (abs(cross) < 12.5 * scale + 2) & (abs(along) < 23 * scale + 3)
    )
    side = cross[dark & (along > -13 * scale) & (along < -6 * scale)]
    if len(side) < 3:
        raise ValueError("The terminal shadow is not resolved on the paving.")
    edge_lo, edge_hi = np.quantile(side, [0.025, 0.975])
    center = (edge_lo + edge_hi) / 2
    width = (edge_hi - edge_lo) / 2
    crest = along[dark & (abs(cross - center) < max(2, width * 0.73))]
    if len(crest) < 5:
        raise ValueError("The shadow crest and side widths are not both visible.")
    tip = float(np.quantile(crest, 0.99))
    found = np.array(seed) + (tip - width) * unit + center * across
    return {
        "center": found.tolist(),
        "outer_crest_px": tip,
        "half_shadow_width_px": float(width),
        "cutoff": float(cutoff),
        "thresholded_shadow_pixels": int(dark.sum()),
    }


def center_edges(points: list[Record | None]) -> list[list[int]]:
    indexes = ((0, 2), (0, 1), (1, 3), (2, 3))
    bands = []
    for i, pair in enumerate(indexes):
        ab = [points[p]["bounds"][i % 2] for p in pair if points[p] is not None]
        lower, upper = max(a[0] for a in ab), min(a[1] for a in ab)
        if lower > upper:
            raise ValueError(f"Opposite marks do not support a rectangular edge: {ab}.")
        bands.append([floor(lower * 1000), ceil(upper * 1000)])
    return bands


def measure(path: Path, record: Record, size: int | None) -> Record:
    role = record["role"]
    with Image.open(path) as source:
        image = source.convert("RGB")
        native_width, native_height = image.size
        width = size or native_width
        if width != native_width:
            image = image.resize(
                (width, round(native_height * width / native_width)),
                Image.Resampling.LANCZOS,
            )
    im = np.array(image)
    sx, sy = image.width / native_width, image.height / native_height
    seed_data = record["renderer_locator_seeds_px"]
    seeds = {
        key: [(val[0] - 0.5) * sx, (val[1] - 0.5) * sy]
        for key, val in seed_data.items()
    }
    scale = min(sx, sy)
    out = {
        "role": role,
        "resolution": list(image.size),
        "raster_rgb_sha256": sha256(im.tobytes()).hexdigest(),
    }
    if role == 4:
        values = []
        for index in range(2):
            point = seeds[f"stop{index}"]
            patch, x, y = region(im, point, 15 * scale + 1)
            disk = (x - point[0]) ** 2 + (y - point[1]) ** 2 < (12 * scale) ** 2
            values.append(float(shade(patch, "cream")[disk].mean()))
        if abs(values[0] - values[1]) < 0.35:
            raise ValueError(
                f"Engaged silver tongue has no robust brightness lead: {values}"
            )
        out["fits_second_stop"] = bool(values[1] > values[0])
        out["cream_fraction_by_stop"] = values
        return out

    radius = 12.0 * scale + 1.6
    spread = 0.49 if size else 0.57
    pixels, chart = rectified_chart(im, seeds, scale, spread, role)
    out.update(
        calibration_pixels=pixels,
        calibration_uncertainty_px=spread,
        rectification_contraction=chart.error_contraction,
        rectification_condition=chart.condition,
    )

    def fitted(point: list[float], tol: float = 0.62) -> Record:
        return chart.bounded(point, [tol, tol])

    def marks(keys: list[str], rims: list[str], tol: float = 0.62) -> list[Record]:
        return [
            fitted(marker(im, seeds[key], radius, rim), tol)
            for key, rim in zip(keys, rims, strict=True)
        ]

    if role == 1:
        foot = marker(im, seeds["foot"], 16 * scale + 2, "orange", filled=True)
        terminal = shadow_tip(im, foot, seeds["shadow"], scale)
        roots = fitted(foot, (1.0 if size else 1.35))
        tips = fitted(terminal["center"], (1.4 if size else 2.0))
        # The round collar and pavement can sit up to 20 mm apart vertically;
        # the resulting ground-plane error is included in the two locator bands.
        slopes = []
        h = [2.195, 2.205]
        for a, b in zip(roots["bounds"], tips["bounds"], strict=True):
            run_lo, run_hi = b[0] - a[1] - 0.012, b[1] - a[0] + 0.012
            vals = [r / z for r in (run_lo, run_hi) for z in h]
            slopes.append([floor(min(vals) * 1000), ceil(max(vals) * 1000)])
        out.update(
            foot=roots,
            terminal=terminal,
            shadow_tip=tips,
            slope=slopes,
            height_mm=[2195, 2205],
        )
    if role in (2, 3):
        indices = range(4) if role == 2 else range(1, 4)
        corners = marks([f"corner{i}" for i in indices], ["orange"] * len(indices))
        if role == 3:
            corners.insert(0, None)  # The stop hardware covers the near-left peg.
        dims = center_edges(corners)
        if role == 3 and size is not None:
            dims[3] = [dims[3][0] - 6, dims[3][1] + 6]
        out.update(
            corners=corners,
            rectangle_mm=dims,
            height_mm=([2635, 2645] if role == 2 else [1185, 1195]),
        )
        if role == 3:
            stops = marks(["stop0", "stop1"], ["green"] * 2)
            lo0, hi0 = stops[0]["bounds"][0]
            lo1, hi1 = stops[1]["bounds"][0]
            out.update(
                stops=stops,
                shift_mm=[floor((lo1 - hi0) * 1000), ceil((hi1 - lo0) * 1000)],
            )
    if role == 5:
        out["beds"] = {}
        out["bed_corners"] = {}
        for key in "ABCD":
            rim = "green" if key in "AC" else "rust"
            corners = marks([f"{key}{i}" for i in range(4)], [rim] * 4)
            out["beds"][key] = center_edges(corners)
            out["bed_corners"][key] = corners
    return out
