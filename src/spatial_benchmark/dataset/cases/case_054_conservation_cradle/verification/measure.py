"""Measure the cradle offsets from its original photographed chart and round caps."""

from hashlib import sha256
from math import ceil, floor
from pathlib import Path

import cv2
import numpy as np
from numpy.typing import NDArray
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds

from spatial_benchmark.dataset.cases.case_054_conservation_cradle.model import (
    chart_marks,
)

Array = NDArray[np.float64]


def local(rgb: Array, center: Array, radius: int) -> tuple[Array, Array, Array]:
    u, v = np.rint(center).astype(int)
    ys, xs = np.mgrid[
        max(0, v - radius) : v + radius + 1, max(0, u - radius) : u + radius + 1
    ]
    xs = xs[:, : max(0, rgb.shape[1] - max(0, u - radius))]
    ys = ys[: max(0, rgb.shape[0] - max(0, v - radius)), : xs.shape[1]]
    xs = xs[: ys.shape[0]]
    return rgb[ys, xs].astype(float), xs.astype(float), ys.astype(float)


def centered(weights: Array, xs: Array, ys: Array) -> Array | None:
    weight = float(np.sum(weights))
    if weight < 6.0:
        return None
    return np.array((np.sum(weights * xs) / weight, np.sum(weights * ys) / weight))


def chart_dot(rgb: Array, seed: Array, role: int) -> Array | None:
    radius = 9 if role <= 2 else 6
    patch, xs, ys = local(rgb, seed, radius)
    red, green, blue = np.moveaxis(patch, -1, 0)
    blue_dark = np.maximum(0, np.minimum(blue - red, green - red) - 8)
    distance = np.hypot(xs - seed[0], ys - seed[1])
    weights = blue_dark * np.clip((208 - red) / 80, 0, 1) * (distance < radius - 1)
    point = centered(weights, xs, ys)
    if point is not None and np.linalg.norm(point - seed) > 3:
        return None
    return point


def roller_cap(rgb: Array, seed: Array, role: int) -> Array:
    radius = 37 if role <= 2 else 11
    patch, xs, ys = local(rgb, seed, radius)
    red, green, blue = np.moveaxis(patch, -1, 0)
    distance = np.hypot(xs - seed[0], ys - seed[1])
    light = np.minimum(np.minimum(red, green), blue)
    outer = (distance >= 0.78 * radius) & (distance < radius - 1)
    shoulder = np.percentile(light[outer], 55)
    weights = np.maximum(0, light - max(shoulder + 12, 177)) * (distance < radius - 1)
    mark = centered(weights, xs, ys)
    if mark is None or np.linalg.norm(mark - seed) > 3:
        raise ValueError(f"No isolated bright roller cap center near {seed}: {mark}")
    return mark


def registered(xy: Array, pixels: Array) -> tuple[Array, Array, Array]:
    transform, mask = cv2.findHomography(xy, pixels, cv2.RANSAC, 0.90)
    if transform is None:
        raise ValueError("No non-degenerate photographed plate chart.")
    keep = mask.ravel().astype(bool)
    if (
        np.count_nonzero(keep) < 7
        or np.linalg.matrix_rank(xy[keep] - xy[keep].mean(axis=0)) != 2
    ):
        raise ValueError("Too few noncollinear chart marks.")
    transform, _ = cv2.findHomography(xy[keep], pixels[keep], 0)
    projected = cv2.perspectiveTransform(xy[keep].reshape(1, -1, 2), transform)[0]
    errors = np.linalg.norm(projected - pixels[keep], axis=1)
    return transform, keep, errors


def rectified(mark: Array, chart: Array) -> Array:
    p = np.linalg.solve(chart, np.r_[mark, 1.0])
    return p[:2] / p[2]


def project(points: Array, chart: Array) -> Array:
    extended = np.column_stack((points, np.ones(len(points))))
    data = extended @ chart.T
    return data[:, :2] / data[:, 2, None]


def sample_gray(gray: Array, xy: Array, h: Array) -> Array:
    p = project(xy, h)
    return cv2.remap(
        gray.astype(np.float32),
        p[:, 0].astype(np.float32),
        p[:, 1].astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    ).ravel()


def scan_stone_face(
    gray: Array, center: Array, chart: Array, axis: int, sign: int
) -> float:
    other = 1 - axis
    edge = (1.15, 0.84)[axis] * sign
    normal = np.linspace(-0.035, 0.035, 141)
    found = []
    for d in (-0.32, -0.27, -0.20, -0.15, 0.15, 0.20, 0.27, 0.32):
        horizontal = float(center[other] + d)
        if abs(horizontal) > (1.15, 0.84)[other] - 0.13:
            continue
        xy = np.repeat(center[None, :], len(normal), axis=0)
        xy[:, axis] = edge + sign * normal
        xy[:, other] = horizontal
        values = sample_gray(gray, xy, chart)
        signal = np.convolve(values, np.array([0.2, 0.6, 0.2]), mode="same")
        slopes = signal[6:-6] - signal[2:-10]
        allowed = np.flatnonzero(abs(normal[4 : 4 + len(slopes)]) < 0.012)
        candidate = allowed[np.argmin(slopes[allowed])]
        index = int(candidate) + 4
        if slopes[candidate] < -2.6:
            found.append(normal[index])
    if len(found) < 2:
        raise ValueError("Could not track a clear stone face beside the contact.")
    return float(edge + sign * np.median(found))


def scan_radius(
    gray: Array, center: Array, chart: Array, axis: int, sign: int
) -> float:
    normal = np.linspace(0.086, 0.145, 119)
    discovered = []
    along = 1 - axis
    for angular in (-0.38, -0.22, 0.0, 0.22, 0.38):
        ray = np.zeros(2)
        ray[axis] = sign * np.sin(angular)
        ray[along] = np.cos(angular)
        for flip in (-1, 1):
            base = center + flip * normal[:, None] * ray
            values = sample_gray(gray, base, chart)
            smooth = np.convolve(values, np.array([0.18, 0.64, 0.18]), mode="same")
            slope = smooth[7:-6] - smooth[2:-11]
            for i in np.argsort(slope)[::-1]:
                index = int(i) + 4
                if slope[i] < 6:
                    break
                if 0.102 < normal[index] < 0.128:
                    discovered.append(float(normal[index]))
                    break
    if len(discovered) < 2:
        raise ValueError("Roller radial outline is not resolved in the original.")
    return float(np.median(discovered))


def contacts(role: int) -> dict[str, tuple[int, int, int]]:
    if role == 1:
        return {"cap": (0, -1, 1)}
    if role == 2:
        return {"cap": (1, -1, 0)}
    return {"right": (0, 1, 1), "top": (1, 1, 0)}


def photo_measure(path: Path, seeds: Record, role: int) -> Record:
    with Image.open(path) as source:
        rgb = np.array(source.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    options = "old".split() if role in (1, 2) else list("AB" if role == 3 else "CD")
    markers = chart_marks()
    outcome = {}
    for letter in options:
        coordinates = []
        observed = []
        names = []
        for key, (x, y) in markers.items():
            name = f"{letter}:{key}"
            if name not in seeds:
                continue
            uv = chart_dot(rgb, np.array(seeds[name]), role)
            if uv is None:
                continue
            coordinates.append((x, y))
            observed.append(uv)
            names.append(key)
        xy, uv = np.array(coordinates), np.array(observed)
        h, selected, pixel_errors = registered(xy, uv)
        fit = np.column_stack((uv[selected], xy[selected]))
        family = FloorBounds.fit(
            fit.tolist(), [max(0.85, float(e) + 0.35) for e in pixel_errors]
        )
        rows = {}
        for side, (normal, sign, along) in contacts(role).items():
            mark = roller_cap(rgb, np.array(seeds[f"{letter}:{side}"]), role)
            center = rectified(mark, h)
            fit_guard = (
                np.array(family.ground_band(mark.tolist(), 1.05))
                + family.tile_origin[:, None]
            )
            # Cap tip and chart inlays are flush to within the visibly thin embossed tops.
            compare = fit_guard[along] + np.array((-0.005, 0.005))
            band = [floor(1000 * compare[0]), ceil(1000 * compare[1])]
            face = scan_stone_face(gray, center, h, normal, sign)
            radius = scan_radius(gray, center, h, normal, sign)
            gap = sign * (center[normal] - face) - radius
            if abs(gap) > 0.018:
                raise ValueError(
                    f"The photographed rim and face do not support tangent contact: {gap}"
                )
            rows[side] = {
                "cap_center_px": mark.tolist(),
                "cap_in_plate_chart_m": center.tolist(),
                "offset_m": float(center[along]),
                "offset_band_mm": band,
                "coplanar_offset_allowance_m": 0.005,
                "estimated_stone_face_m": face,
                "estimated_dark_rim_radius_m": radius,
                "observed_face_to_rim_gap_m": float(gap),
            }
        outcome[letter] = {
            "marks": {
                k: p.tolist()
                for k, p, keep in zip(names, uv, selected, strict=True)
                if keep
            },
            "pixel_reprojection_max": float(max(pixel_errors)),
            "image_homography": h.tolist(),
            "contacts": rows,
        }
    return {"sha256": sha256(path.read_bytes()).hexdigest(), "views": outcome}
