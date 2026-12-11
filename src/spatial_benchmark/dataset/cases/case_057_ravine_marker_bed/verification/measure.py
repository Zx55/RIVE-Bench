"""Read the along-face survey charts and mineral bands in the native ravine photos."""

from hashlib import sha256
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Self

import cv2
import numpy as np
from numpy.typing import NDArray
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds

from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.model import (
    FACES,
    chart_coordinates,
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
    radius = 12
    patch, xs, ys = local(rgb, seed, radius)
    red, green, blue = np.moveaxis(patch, -1, 0)
    blue_dark = np.maximum(0, np.minimum(blue - red, green - red) - 8)
    distance = np.hypot(xs - seed[0], ys - seed[1])
    weights = blue_dark * np.clip((208 - red) / 80, 0, 1) * (distance < radius - 1)
    point = centered(weights, xs, ys)
    if point is not None and np.linalg.norm(point - seed) > 3:
        return None
    return point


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


Band = tuple[float, float]
MARKER_PAD_M = 0.011
TRACE_PAD_M = 0.017


@dataclass(frozen=True)
class Chart:
    h: Array
    family: FloorBounds
    marks: Record

    def band(self: Self, pixel: Array, padding: float, radius: float) -> Array:
        bounds = np.array(self.family.ground_band(pixel.tolist(), radius))
        bounds += self.family.tile_origin[:, None]
        return bounds + np.array((-padding, padding))


def photo_chart(rgb: Array, role: int, loci: Record) -> Chart:
    historic = chart_coordinates(role)
    k = []
    xy = []
    uv = []
    for name, slot in historic.items():
        if name not in loci:
            continue
        seed = np.array(loci[name])
        point = chart_dot(rgb, seed, role)
        if point is not None:
            k.append(name)
            xy.append(slot)
            uv.append(point)
    world, pixels = np.array(xy), np.array(uv)
    h, keep, error = registered(world, pixels)
    accepted = np.column_stack((pixels[keep], world[keep]))
    radii = [max(0.95, float(e) + 0.30) for e in error]
    fit = FloorBounds.fit(accepted.tolist(), radii)
    for index in (0, 1):
        accepted_column = [
            tag
            for tag, present in zip(k, keep, strict=True)
            if present and tag.startswith(f"pier:{index}:")
        ]
        if len(accepted_column) < 4:
            raise ValueError(
                f"Both masonry stacks must supply four visible courses in role {role}."
            )
    return Chart(
        h,
        fit,
        {
            "coordinates_layout": "signed along-face station and height above the common path",
            "photo_fit_reprojection_max_px": float(max(error)),
            "image_homography": h.tolist(),
            "witnesses": {
                k[i]: {
                    "center_px": pixels[i].tolist(),
                    "station_and_height_m": world[i].tolist(),
                }
                for i in range(len(k))
                if keep[i]
            },
        },
    )


def sample(rgb: Array, uv: Array) -> Array:
    return cv2.remap(
        rgb.astype(np.float32),
        uv[:, 0].astype(np.float32),
        uv[:, 1].astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    ).reshape(-1, 3)


def colored_sequence(
    line: Array, lower: int, upper: int, step: float
) -> tuple[str, list, list]:
    border = int(round(0.030 / step))
    low = np.median(line[lower - border - 3 : lower - border + 4], axis=0)
    high = np.median(line[upper + border - 3 : upper + border + 4], axis=0)
    bias = float((low[0] - low[1]) - (high[0] - high[1]))
    if abs(bias) < 12.0:
        raise ValueError("The adjacent rust and sage laminae are unresolved.")
    return ("lo" if bias > 0 else "hi"), low.round(3).tolist(), high.round(3).tolist()


def trace_mark(rgb: Array, chart: Chart, seed: Array) -> Record:
    u, z = rectified(seed, chart.h)
    delta = np.linspace(-0.216, 0.216, 181)
    rows = np.column_stack((np.full(len(delta), u), z + delta))
    pixel_axis = project(rows, chart.h)
    sample_reads = np.array(
        [
            sample(rgb, project(rows + np.array((j, 0)), chart.h))
            for j in (-0.010, 0, 0.010)
        ]
    )
    rgb_values = np.median(sample_reads, axis=0)
    luma = rgb_values @ np.array((0.25, 0.62, 0.13))
    middle = len(luma) // 2
    inner = float(np.median(luma[middle - 12 : middle + 13]))
    shoulders = float(np.median(np.r_[luma[:23], luma[-23:]]))
    if shoulders - inner < 19:
        raise ValueError(
            "The dark geological center is not readable in this neighborhood."
        )
    threshold = inner + 0.45 * (shoulders - inner)
    dark = luma < threshold
    centers = np.flatnonzero(dark)
    if len(centers) == 0:
        raise ValueError("No dark core on a tracked mineral trace.")
    hit = centers[np.argmin(abs(centers - middle))]
    if abs(hit - middle) > 12:
        raise ValueError("The dark core and its matching mark are too far apart.")
    low, high = int(hit), int(hit)
    while low > 0 and dark[low - 1]:
        low -= 1
    while high < len(dark) - 1 and dark[high + 1]:
        high += 1
    step = float(delta[1] - delta[0])
    if not (0.13 < (high - low) * step < 0.251) or low < 23 or high > len(dark) - 24:
        raise ValueError(
            "The dark core does not have two independently readable edges."
        )
    cls, low_rgb, high_rgb = colored_sequence(rgb_values, low, high, step)
    # The photographed edges, rather than the preselected crop center, locate the core.
    loc = float(z + (delta[low] + delta[high]) / 2)
    mark = project(np.array(((u, loc),)), chart.h)[0]
    box = chart.band(mark, TRACE_PAD_M, 1.15).tolist()
    return {
        "class": cls,
        "edge_pixels_px": [pixel_axis[low].tolist(), pixel_axis[high].tolist()],
        "center_px": mark.tolist(),
        "station_and_height_m": [float(u), loc],
        "observed_bounds_m": box,
        "bottom_lamina_rgb": low_rgb,
        "top_lamina_rgb": high_rgb,
    }


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Band, b: Band) -> Band:
    xs = [x * y for x in a for y in b]
    return min(xs), max(xs)


def intersect(items: list[Band]) -> Band:
    left, right = max(i[0] for i in items), min(i[1] for i in items)
    if left > right:
        raise ValueError("Measured trace bands disagree after calibration.")
    return left, right


def trace_bounds(rows: list[Record]) -> Record:
    if len(rows) < 4:
        raise ValueError("A stripe needs at least four confirmed source marks.")
    charts = sorted([r["observed_bounds_m"] for r in rows], key=lambda p: p[0][0])
    slopes = []
    for (p0, h0), (p1, h1) in combinations(charts, 2):
        span = sub(p1, p0)
        if span[0] > 1.30:
            slopes.append(mul(sub(h1, h0), (1 / span[1], 1 / span[0])))
    if len(slopes) < 3:
        raise ValueError("The trace mark baselines are too short.")
    slope = intersect(slopes)
    intercept = intersect([sub(h, mul(slope, u)) for u, h in charts])
    return {"slope_per_m": list(slope), "intercept_m": list(intercept)}


def trace_view(rgb: Array, role: int, loci: Record, chart: Chart) -> Record:
    all_rows = {"lo": [], "hi": []}
    failures = []
    for key, pixels in loci.items():
        if key.startswith("trace:"):
            try:
                measured = trace_mark(rgb, chart, np.array(pixels))
            except ValueError as exc:
                failures.append({"region": key, "reason": str(exc)})
            else:
                all_rows[measured["class"]].append(measured)
    return {
        "trace_centers": all_rows,
        "trace_bounds": {kind: trace_bounds(rows) for kind, rows in all_rows.items()},
        "discarded_crops": failures,
    }


def bright_marker(rgb: Array, seed: Array, chart: Chart) -> Array:
    u, z = rectified(seed, chart.h)
    span = project(np.array(((u + 0.07, z), (u - 0.07, z))), chart.h)
    radius = int(np.ceil(np.linalg.norm(span[0] - span[1]) * 0.52)) + 1
    patch, xs, ys = local(rgb, seed, radius)
    luma = patch @ np.array((0.26, 0.61, 0.13))
    dist = np.hypot(xs - seed[0], ys - seed[1])
    outside = (dist >= radius * 0.72) & (dist < radius - 1)
    low = float(np.median(luma[outside]))
    weights = np.maximum(0, luma - low - 17) * (dist < radius - 1)
    mark = centered(weights, xs, ys)
    if mark is None or np.linalg.norm(mark - seed) > 3.0:
        raise ValueError("A pale bolt center is not resolved.")
    return mark


def probe_view(rgb: Array, role: int, loci: Record, chart: Chart) -> Record:
    axis, fixed, *_ = FACES[role]
    measured = {}
    for letter in "AB" if role == 4 else "CD":
        points = []
        for i in range(2):
            key = f"marker:{letter}:{i}"
            marker = bright_marker(rgb, np.array(loci[key]), chart)
            u, z = rectified(marker, chart.h)
            bounds = chart.band(marker, MARKER_PAD_M, 1.20).tolist()
            fixed_bound = [fixed - 0.012, fixed + 0.012]
            coordinate = [u, fixed, z] if axis == "x" else [fixed, u, z]
            boxes = (
                [bounds[0], fixed_bound, bounds[1]]
                if axis == "x"
                else [fixed_bound, bounds[0], bounds[1]]
            )
            points.append(
                {
                    "marker_center_px": marker.tolist(),
                    "point_m": list(map(float, coordinate)),
                    "point_bounds_m": boxes,
                }
            )
        measured[letter] = points
    return {"marker_pairs": measured}


def specimen(rgb: Array, loci: Record) -> Record:
    selected = []
    observations = {}
    for kind in ("lo", "hi"):
        marks = np.array([loci[f"sample:{kind}:{j}"] for j in range(8)])
        width = np.linalg.norm(marks[-1] - marks[0])
        local_scale = width / (14.0 - 13.35)
        # Marks are broad neighborhoods on both equally viable seams.
        # Inspect paired dark cores for the luminous terminal and compare the
        # sage/rust palette on an adjacent uninterrupted portion of each core.
        core = marks[4]
        radius = round(local_scale * 0.074)
        patch, xs, ys = local(rgb, core, radius)
        intensity = np.min(patch, axis=2)
        middle = np.hypot(xs - core[0], ys - core[1]) < radius * 0.84
        brightness = float(np.median(intensity[middle]))
        shiny = (intensity > brightness + 42) & (intensity > 148) & middle
        size = int(np.count_nonzero(shiny))
        away = marks[7]
        zdir = np.array((0.0, -1.0))
        # Near frontal split-face camera. Relative order is visible directly.
        offsets = np.array((-0.145, -0.131, -0.117, 0.117, 0.131, 0.145)) * local_scale
        band_colors = sample(rgb, away + offsets[:, None] * zdir)
        below = np.median(band_colors[:3], axis=0)
        above = np.median(band_colors[3:], axis=0)
        contrast = float((below[0] - below[1]) - (above[0] - above[1]))
        if abs(contrast) < 8:
            raise ValueError("The sample lamination fingerprints are not resolved.")
        marker = "lo" if contrast > 0 else "hi"
        if marker != kind:
            raise ValueError(
                "Specimen color order disagrees with the source seam reading."
            )
        if size > 14:
            selected.append(marker)
        observations[marker] = {
            "focus_px": core.tolist(),
            "bright_vein_core_pixels": size,
            "bottom_lamina_rgb": below.tolist(),
            "top_lamina_rgb": above.tolist(),
        }
    if len(selected) != 1:
        raise ValueError(f"The fork must touch exactly one dark core: {observations}.")
    return {"selected": selected[0], "fork_pixel_evidence": observations}


def photo_measure(path: Path, loci: Record, role: int) -> Record:
    with Image.open(path) as image:
        rgb = np.array(image.convert("RGB"))
    raw = {"sha256": sha256(path.read_bytes()).hexdigest()}
    if role == 3:
        return raw | specimen(rgb, loci)
    chart = photo_chart(rgb, role, loci)
    data = (
        trace_view(rgb, role, loci, chart)
        if role in (1, 2)
        else probe_view(rgb, role, loci, chart)
    )
    return raw | {"chart": chart.marks} | data
