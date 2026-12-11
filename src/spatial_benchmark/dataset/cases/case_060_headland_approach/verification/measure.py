"""Rectify marked RGB neighborhoods near the two square forecourt bays."""

from hashlib import sha256
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from spatial_benchmark.dataset.authoring.spec import Record

KEYS = ("yellow_square", "white_diamond", "red_ring", "blue_cross")
# The two adjacent square modules define one common similarity class.
# A side is assigned 1.63 chart units; an arbitrary common scale gives the same signs.
CHART_CENTER = np.array((0.01, -2.605))
CHART_UNIT = 1.63
CHART_CORNERS = np.array(((-1.0, 0.5), (1.0, 0.5), (-1.0, -0.5), (1.0, -0.5)))


def equations(uv: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    cc = []
    for (x, y), (u, v) in zip(CHART_CORNERS, uv, strict=True):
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
            # Inlays, the floor plate outline and trail center disks sit above the
            # common level by millimetres. The pixel box includes parallax for
            # their visible relief. One fixed 3 mm rounding allowance remains.
            rounded = est * CHART_UNIT + CHART_CENTER[k]
            expanded = tol * CHART_UNIT + 0.003
            coords.append(rounded)
            bounds.append(
                [floor((rounded - expanded) * 1000), ceil((rounded + expanded) * 1000)]
            )
        return {
            "center": coords,
            "millimeter_bounds": bounds,
            "positive_denominator_lower": float(low_den),
        }


class Nadir:
    def __init__(self, uv: list[list[float]], tolerance: float = 0.66) -> None:
        tl, tr, bl, br = np.array(uv)
        self.center = np.mean((tl, tr, bl, br), axis=0)
        x_axis = (tr - tl + br - bl) / 4
        self.pixel_scale = float(np.linalg.norm(x_axis))
        if self.pixel_scale < 100:
            raise ValueError("The straight-down level chart is too small.")
        self.rotation = np.array((x_axis, (x_axis[1], -x_axis[0]))) / self.pixel_scale
        self.key_error = tolerance
        predicted = self.center + CHART_CORNERS @ self.rotation * self.pixel_scale
        self.chart_residual = float(np.max(np.abs(predicted - uv)))
        if self.chart_residual > 2 * tolerance:
            raise ValueError(
                "The visible two-square chart is inconsistent with a similarity."
            )

    def bounded(self, point: list[float], feature_error: float = 1.35) -> Record:
        xy = (
            self.rotation @ (np.array(point) - self.center)
        ) * CHART_UNIT / self.pixel_scale + CHART_CENTER
        # Pixel-center localization, and a few millimetres along the level
        # plane for the physical marker relief visible above the board.
        deviation = feature_error * np.sqrt(2) * CHART_UNIT / self.pixel_scale + 0.012
        return {
            "center": xy.tolist(),
            "millimeter_bounds": [
                [floor((v - deviation) * 1000), ceil((v + deviation) * 1000)]
                for v in xy
            ],
        }

    def transfer(self, post: Record) -> list[list[int]]:
        source_box = np.array(post["millimeter_bounds"]) / 1000
        max_displacement = np.max(np.abs(source_box - CHART_CENTER[:, None]), axis=1)
        normalized = np.linalg.norm(max_displacement) / CHART_UNIT
        # Each coordinate of the actual chart origin and one-square vector
        # differs from the nominal fit by at most the key location error.
        # Applying the fixed inverse similarity gives this bound on local target coordinates.
        displacement = (
            np.sqrt(2)
            * self.key_error
            * (1 + normalized)
            * CHART_UNIT
            / self.pixel_scale
            + 0.004
        )
        return [
            [floor((a - displacement) * 1000), ceil((b + displacement) * 1000)]
            for a, b in source_box
        ]


def select_bell(im: np.ndarray) -> Record:
    def proportion(y0: int, y1: int, x0: int, x1: int, kind: str) -> float:
        r, g, b = im[y0:y1, x0:x1].astype(np.int16).transpose(2, 0, 1)
        if kind == "teal":
            return float(((g - r > 17) & (b - r > 13)).mean())
        return float(((r - g > 19) & (g - b > 20)).mean())

    upper = proportion(420, 457, 705, 748, "teal")
    middle_teal = proportion(569, 648, 705, 748, "teal")
    middle_brass = proportion(569, 648, 705, 748, "brass")
    brass_right = proportion(564, 644, 779, 846, "brass")
    if min(upper, brass_right) < 0.85 or max(middle_teal, middle_brass) < 0.86:
        raise ValueError("The measured silhouette ordering is ambiguous.")
    return {
        "behind": middle_teal > middle_brass,
        "upper_mullion_teal": upper,
        "overlap_teal": middle_teal,
        "overlap_brass": middle_brass,
        "beside_mullion_brass": brass_right,
        "crops_yxyx": [
            [420, 457, 705, 748],
            [569, 648, 705, 748],
            [564, 644, 779, 846],
        ],
    }


def collar_pins(
    image: np.ndarray, seed: list[float], width: int, height: int
) -> Record:
    x, y = map(round, seed)
    crop = image[y - height : y + height, x - width : x + width].astype(np.int16)
    red, green, blue = crop.transpose(2, 0, 1)
    fitted = (green - red > 42) & (green - blue > 58)
    labels, count = ndimage.label(fitted)
    centers = []
    for region in range(1, count + 1):
        selection = labels == region
        if np.count_nonzero(selection) < 16:
            continue
        cy, cx = ndimage.center_of_mass(selection)
        centers.append([float(cx + x - width), float(cy + y - height)])
    if len(centers) not in (2, 3):
        raise ValueError(
            f"A photographed collar does not show complete pins: {seed}, {centers}."
        )
    return {"pin_count": len(centers), "pin_centers_px": centers}


def observed(path: Path, marks: Record, role: int, seeds: Record) -> Record:
    with Image.open(path) as image:
        array = np.asarray(image.convert("RGB"))
    if array.shape != (1235, 1560, 3):
        raise ValueError("RGB crop marks apply only to the reviewed native resolution.")
    result = {
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "decoded_sha256": sha256(array.tobytes()).hexdigest(),
    }
    if role == 4:
        return result | select_bell(array)
    if role == 5:
        return result | collar_pins(array, seeds["collar"], 345, 125)

    # Marks are reviewed on RGB crops of the physical intersections or discs.
    # Seeds are used to inspect and check the documented center-marker color.
    for key, (x, y) in marks.items():
        crop = array[round(y) - 2 : round(y) + 3, round(x) - 2 : round(x) + 3]
        r, g, b = np.median(crop, axis=(0, 1))
        if key == "blue_cross" and g - r < 20:
            raise ValueError(f"Missing teal cross near observed center {x, y}.")
        if key == "white_diamond" and not (r > 158 and g - b < 23):
            raise ValueError(f"Missing white diamond near observed center {x, y}.")
        if len(key) == 2 and key[1] != "1" and not (r < 75 and g > r + 12):
            raise ValueError(
                f"Missing inset stripe endpoint near observed center {key} {x, y}."
            )
        if key not in KEYS and key.startswith("post") and not (g > r):
            raise ValueError(f"Missing round-post center at {x, y}.")

    pixel_keys = [marks[key] for key in KEYS]
    if role == 1:
        model = Rectification(pixel_keys, 0.75)
        bounds = {
            k: model.bounded(p, [1.40, 2.05]) for k, p in marks.items() if k not in KEYS
        }
        stress = {
            k: model.bounded(p, [3.0, 3.0]) for k, p in marks.items() if k not in KEYS
        }
        result |= {
            "chart_condition": model.condition,
            "chart_contraction": model.error_contraction,
        }
        collars = {
            f"post_{i}": collar_pins(array, seeds[f"collar_{i}"], 34, 12)
            for i in range(4)
        }
        result |= {
            "pin_counts": {k: v["pin_count"] for k, v in collars.items()},
            "collars": collars,
        }
    else:
        model = Nadir(pixel_keys)
        bounds = {k: model.bounded(p) for k, p in marks.items() if k not in KEYS}
        stress = {k: model.bounded(p, 3.0) for k, p in marks.items() if k not in KEYS}
        result |= {
            "nominal_pixels_per_square": model.pixel_scale,
            "key_residual_px": model.chart_residual,
        }
    return result | {
        "marked_rgb_pixel_centers": marks,
        "positions": bounds,
        "positions_3px": stress,
    }
