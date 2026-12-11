"""Independent rectification of the marked physical survey charts."""

from hashlib import sha256
from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.archives.archived_case_009_annex_chase_intersection.model import (
    FLOOR_CHARTS,
    WALL_CHARTS,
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
    if kind == "cream":
        return (r > 121) & (g > 112) & (r - g < 34) & (g - b > 5) & (r - b < 70)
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
    mask = inset & (x >= xr.min()) & (x <= xr.max()) & (y >= yr.min()) & (y <= yr.max())
    mask &= (x - point[0]) ** 2 + (y - point[1]) ** 2 < (radius * 0.42) ** 2
    if np.count_nonzero(mask) < 2:
        raise ValueError(f"No interior center in {border} rim near {point}.")
    return [float(x[mask].mean()), float(y[mask].mean())]


def mmbox(bounds: list | tuple) -> list[list[int]]:
    return [[floor(lo * 1000), ceil(hi * 1000)] for lo, hi in bounds]


def height_box(
    v: list[float], levels: tuple[float, float, float], uncertainty: float
) -> tuple[float, float]:
    z0, z1, z2 = levels

    def components(points: list | tuple) -> tuple[float, float]:
        a, b, c, p = points
        x = (p - a) * (b - c) * (z1 - z0)
        y = (p - c) * (b - a) * (z1 - z2)
        return x * z2 - y * z0, x - y

    nums, denoms = zip(
        *(
            components([p + u * uncertainty for p, u in zip(v, corner, strict=True)])
            for corner in product((-1, 1), repeat=4)
        ),
        strict=True,
    )
    if not (min(denoms) > 0 or max(denoms) < 0):
        raise ValueError("Vertical datum cross-ratio may have a pole.")
    values = [n / d for n, d in zip(nums, denoms, strict=True)]
    return min(values) - 0.002, max(values) + 0.002


def select_mark(
    im: np.ndarray, seed: list[float], border: str, r: float, fill: bool = False
) -> list[float]:
    return marker(im, seed, r, border, fill)


def observe(path: Path, info: Record, role: int, width: int | None = None) -> Record:
    with Image.open(path) as f:
        photo = f.convert("RGB")
    factor = (width or photo.width) / photo.width
    if width is not None:
        photo = photo.resize(
            (width, round(photo.height * factor)), Image.Resampling.LANCZOS
        )
    im = np.array(photo)
    data = {
        "png_sha256": sha256(path.read_bytes()).hexdigest(),
        "read_rgb_sha256": sha256(im.tobytes()).hexdigest(),
        "size": [photo.width, photo.height],
    }
    p = {k: [factor * t - 0.5 for t in point] for k, point in info["points"].items()}
    wall = role in WALL_CHARTS
    physical = (WALL_CHARTS if wall else FLOOR_CHARTS)[role][1]
    charts = [
        select_mark(
            im,
            p[f"chart{i}"],
            "yellow" if i in (0, 3) else "blue",
            max(3.25, (30 if role == 6 else 8.5) * factor),
        )
        for i in range(4)
    ]
    chart = Rectification(charts, physical, 0.70 if width else 0.90)
    result = {}
    if wall:
        for name in ("gauge",) if role == 6 else ("socket0", "socket1"):
            pix = select_mark(
                im, p[name], "bronze", max(4.0, (37 if role == 6 else 12) * factor)
            )
            v = chart.bounded(pix, [0.75, 0.75])
            result[name] = {
                "pixel": pix,
                "calibrated": mmbox(v["bounds"]),
                "center_m": v["center"],
                "denominator": v["positive_denominator_lower"],
            }
    else:
        platform = FLOOR_CHARTS[role][0]
        for k, levels in info["stand_heights"].items():
            pin_names = tuple(f"{k}_foot{i}" for i in range(4))
            pins = {}
            for i, name in enumerate(pin_names):
                try:
                    if name in p:
                        pins[i] = select_mark(
                            im, p[name], "orange", max(3.5, 7 * factor), True
                        )
                except ValueError:
                    pass
            pairs = [
                (pins[i], pins[j])
                for i, j in ((0, 3), (1, 2))
                if i in pins and j in pins
            ]
            if not pairs:
                raise ValueError(f"No complete diagonal of footprint pins for {k}.")
            obs = [chart.bounded(v, [0.72, 0.72]) for pair in pairs for v in pair]
            xy = np.mean([v["center"] for v in obs], axis=0)
            bounds = np.mean([v["bounds"] for v in obs], axis=0)
            height = []
            for i in range(3):
                point = p[f"{k}_height{i}"]
                height.append(select_mark(im, point, "green", max(3.3, 6.2 * factor)))
            # The head's pale center is on the marker's forward transverse face.
            head_area, x, y = region(im, p[f"{k}_head"], max(3.3, 5.9 * factor))
            hit = shade(head_area, "cream") & (
                (x - p[f"{k}_head"][0]) ** 2 + (y - p[f"{k}_head"][1]) ** 2
                < max(2.8, 4.2 * factor) ** 2
            )
            if np.count_nonzero(hit) < 2:
                raise ValueError(f"No clear center witness at {k}.")
            head = [float(x[hit].mean()), float(y[hit].mean())]
            elevation = height_box(
                [q[1] for q in height] + [head[1]],
                tuple(levels),
                0.69 if width else 0.85,
            )
            result[k] = {
                "foot_pins": pins,
                "head": head,
                "staff_dots": height,
                "staff_levels_m": levels,
                "calibrated": mmbox([*bounds, elevation]),
                "center_m": [*xy, float(np.mean(elevation))],
                "denominator": min(v["positive_denominator_lower"] for v in obs),
                "physical_platform_level_m": platform,
            }
    return data | {
        "chart_points": charts,
        "chart_contraction": chart.error_contraction,
        "record": result,
    }
