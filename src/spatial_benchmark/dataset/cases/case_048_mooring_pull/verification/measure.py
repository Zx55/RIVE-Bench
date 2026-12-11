"""Read force bearings, load joins and cleat sectors from the exact RGB files."""

from hashlib import sha256
from itertools import product
from json import loads
from math import atan2, ceil, cos, floor, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    divide,
)

MARKS = Path(__file__).with_name("marks.json")
GRID_PITCH = 650
GRID_ORIGIN = (-275, -195)
SCALE = 10000
Mark = list[int]


def mark_rectangle(mark: Mark) -> list[tuple[float, float]]:
    u, v, radius = mark
    return list(product((u - radius, u + radius), (v - radius, v + radius)))


def slope_at_line(floor_fit: FloorBounds, line: np.ndarray) -> tuple[Band, int]:
    """Back-project a horizontal marked line with a floor homography.

    Its floor line and the cord lie in intersecting horizontal planes of the
    same view plane, and therefore have the same direction.
    """
    a, b, c = line
    x = np.array([a, 0.0, 0.0, b, 0.0, 0.0, c, 0.0])
    y = np.array([0.0, a, 0.0, 0.0, b, 0.0, 0.0, c])
    ly = floor_fit.range_of(y)
    if ly[0] <= 0 <= ly[1]:
        raise ValueError(
            "The measured rope direction can cross the signed Y denominator."
        )
    sign = -1 if ly[1] < 0 else 1
    if sign < 0:
        x, y = -x, -y
        ly = (-ly[1], -ly[0])

    nx = floor_fit.range_of(-x)
    lo, hi = divide(nx, ly)
    # Optimize linear-fractional comparisons over the same calibration family.
    # Positive denominator makes the test a linear support query at each cut.
    below, above = lo, hi
    for _ in range(14):
        cut = (below + above) / 2
        supported = floor_fit.range_of(-x - cut * y)
        if supported[0] > 0:
            below = cut
        else:
            above = cut

    lower = below
    below, above = lo, hi
    for _ in range(14):
        cut = (below + above) / 2
        supported = floor_fit.range_of(-x - cut * y)
        if supported[1] < 0:
            above = cut
        else:
            below = cut

    return (lower, above), sign


def rope_slope(floor_fit: FloorBounds, first: Mark, second: Mark) -> Band:
    slopes = []
    signs = set()
    for p, q in product(mark_rectangle(first), mark_rectangle(second)):
        u = (np.array(p) - floor_fit.pixel_origin) / 1000
        v = (np.array(q) - floor_fit.pixel_origin) / 1000
        line = np.cross([*u, 1], [*v, 1])
        # Endpoint order fixes a common sign for all denominators, confirmed
        # below in this all-corners interval. For fixed calibration both
        # numerator and denominator are separately affine in each pixel.
        band, sign = slope_at_line(floor_fit, line)
        slopes.append(band)
        signs.add(sign)

    if len(signs) != 1:
        raise ValueError(
            "The signed rope denominator changes across marked pixel corners."
        )
    return min(b[0] for b in slopes), max(b[1] for b in slopes)


def read_floor(grid: list[Mark]) -> FloorBounds:
    unscaled = [
        [u, v, x * GRID_PITCH + GRID_ORIGIN[0], y * GRID_PITCH + GRID_ORIGIN[1]]
        for x, y, u, v, _ in grid
    ]
    # Express the ground homography in metres to condition the LP.
    scaled = [[u, v, x / 1000, y / 1000] for u, v, x, y in unscaled]
    return FloorBounds.fit(scaled, [m[-1] for m in grid])


def refine_floor(rgb: np.ndarray, grid: list[Mark]) -> list[list[float]]:
    """Center each rough mark on the two actually photographed grout ribbons."""
    gray = rgb.astype(np.float64).mean(axis=2)
    initial = read_floor(grid)
    floor_to_image = np.linalg.inv(initial.nominal_inverse)
    steps = np.r_[np.arange(-26, -5, 2), np.arange(7, 28, 2)]
    trials = np.arange(-6, 6.1, 0.25)
    refined = []
    for i, j, guessed_x, guessed_y, _radius in grid:
        here = np.array([guessed_x, guessed_y], dtype=float)
        x = (GRID_ORIGIN[0] + GRID_PITCH * i) / 1000
        y = (GRID_ORIGIN[1] + GRID_PITCH * j) / 1000
        directions = []
        shifts = []
        for dx, dy in ((0.18, 0), (0, 0.18)):
            p = floor_to_image @ [x - dx, y - dy, 1]
            q = floor_to_image @ [x + dx, y + dy, 1]
            tangent = q[:2] / q[2] - p[:2] / p[2]
            tangent /= np.linalg.norm(tangent)
            normal = np.array([-tangent[1], tangent[0]])
            samples = (
                here + steps[None, :, None] * tangent + trials[:, None, None] * normal
            )
            values = ndimage.map_coordinates(
                gray, samples[:, :, ::-1].transpose(2, 0, 1), order=1, mode="nearest"
            )
            scores = np.mean(values, axis=1)
            index = int(np.argmin(scores))
            if index in (0, len(scores) - 1) or np.median(scores) - scores[index] < 4:
                raise ValueError(
                    f"Grout does not form a readable marked joint at {(i, j)}."
                )
            directions.append(normal)
            shifts.append(trials[index])

        observed = here + np.linalg.solve(directions, shifts)
        refined.append([i, j, float(observed[0]), float(observed[1]), 1.35])
    return refined


def bounds(values: list[float]) -> list[int]:
    return [floor(SCALE * min(values) - 0.01), ceil(SCALE * max(values) + 0.01)]


def color_match(rgb: np.ndarray, name: str) -> np.ndarray:
    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    if name == "red":
        return (r - g > 36) & (r - b > 29) & (r > 70)
    return (g - r > 24) & (b - r > 17) & (g > 50)


def rope_endmarks(
    rgb: np.ndarray, roi: list[int], name: str
) -> tuple[Mark, Mark, Record]:
    x0, y0, x1, y1 = roi
    mask = color_match(rgb[y0:y1, x0:x1], name)
    centers = []
    for x in range(mask.shape[1]):
        rows = np.flatnonzero(mask[:, x])
        if len(rows) >= 3:
            centers.append((x0 + x, y0 + float(np.mean(rows))))
    points = np.array(centers)
    if len(points) < 0.8 * (x1 - x0):
        raise ValueError(
            "The dyed approach is not continuously visible in its reviewed crop."
        )
    slope, intercept = np.polyfit(points[:, 0], points[:, 1], 1)
    residuals = points[:, 1] - (slope * points[:, 0] + intercept)
    if float(np.max(np.abs(residuals))) > 2.2:
        raise ValueError("The color cue does not fit one straight approach run.")
    marks = [[x, round(slope * x + intercept), 2] for x in (x0 + 4, x1 - 5)]
    return (
        marks[0],
        marks[1],
        {
            "roi_px": roi,
            "colored_columns": len(points),
            "residual_px": float(np.max(np.abs(residuals))),
        },
    )


def unit_direction(slope: Band, x_sign: int) -> list[list[int]]:
    lo, hi = slope
    if lo <= 0 <= hi:
        raise ValueError(
            "The rope-side orientation is unresolved in the registered frame."
        )
    converted = [
        (x_sign / sqrt(1 + s * s), x_sign * s / sqrt(1 + s * s)) for s in (lo, hi)
    ]
    return [bounds(list(items)) for items in zip(*converted, strict=True)]


def classify_loads(rgb: np.ndarray, bays: Record) -> tuple[dict[str, int], Record]:
    counts, evidence = {}, {}
    for name, bay in bays.items():
        x0, y0, x1, y1 = bay["cord"]
        pixels = int(np.count_nonzero(color_match(rgb[y0:y1, x0:x1], name)))
        other = "teal" if name == "red" else "red"
        cross = int(np.count_nonzero(color_match(rgb[y0:y1, x0:x1], other)))
        if pixels < 55 or cross:
            raise ValueError("The rear cable-to-weight color association failed.")
        x0, y0, x1, y1 = bay["tags"]
        region = rgb[y0:y1, x0:x1]
        dark = (region.max(axis=2) < 137) & (
            region.max(axis=2) - region.min(axis=2) < 64
        )
        components, _ = ndimage.label(dark)
        stamps = []
        for part in ndimage.find_objects(components):
            sy, sx = part
            if (
                13 <= sx.stop - sx.start <= 36
                and 3 <= sy.stop - sy.start <= 15
                and 0 < sx.start < sx.stop < dark.shape[1]
                and 0 < sy.start < sy.stop < dark.shape[0]
            ):
                stamps.append(
                    [x0 + sx.start, y0 + sy.start, x0 + sx.stop, y0 + sy.stop]
                )
        counts[name] = len(stamps)
        evidence[name] = {
            "cord_color_pixels": pixels,
            "tag_bounds_px": stamps,
            "reviewed_rois_px": bay,
        }

    if sorted(counts.values()) != [1, 2]:
        raise ValueError(
            f"The renewed rear image fails the one/two mass decoder: {counts}."
        )
    return counts, evidence


def count_plan_keys(rgb: np.ndarray) -> Record:
    rois = {"red": (1354, 693, 1451, 773), "teal": (155, 655, 248, 766)}
    keys = {}
    for name, (x0, y0, x1, y1) in rois.items():
        mask = color_match(rgb[y0:y1, x0:x1], name)
        components, number = ndimage.label(mask)
        sizes = np.bincount(components.ravel(), minlength=number + 1)
        large = np.flatnonzero(sizes[1:] > 140) + 1
        if len(large) != 1:
            raise ValueError(
                "The plan shows a potentially misleading count of colored floor marks."
            )
        y, x = np.nonzero(components == large[0])
        width, height = int(np.ptp(x)) + 1, int(np.ptp(y)) + 1
        if (width > height) != (name == "red"):
            raise ValueError(
                "The two signed floor keys cannot be distinguished by orientation."
            )
        keys[name] = {
            "count": 1,
            "width_px": width,
            "height_px": height,
            "roi_px": list(rois[name]),
        }
    return keys


def survey_rays(rgb: np.ndarray, marks: Record) -> tuple[Record, Record]:
    y_gaps = np.diff([y for _, y in marks["y_joints"]])
    x_gaps = np.diff([x for x, _ in marks["x_joints"]])
    pitch = float(np.mean([*x_gaps, *y_gaps]))
    if max(abs(np.array([*x_gaps, *y_gaps]) - pitch)) > 2.5:
        raise ValueError(
            "The overhead chart does not hold equal orthogonal paving increments."
        )
    gray = rgb.mean(axis=2)
    for axis, samples in enumerate((marks["x_joints"], marks["y_joints"])):
        for u, v in samples:
            strip = gray[v, u - 12 : u + 13] if axis == 0 else gray[v - 12 : v + 13, u]
            if float(np.min(strip[9:16])) > float(np.median(strip)) - 4:
                raise ValueError(
                    "A marked square-grid center is not grounded in a visible grout joint."
                )

    pairs = {}
    origin = marks["origin"]
    for letter, eyes in marks["eyes"].items():
        pairs[letter] = []
        for eye in eyes:
            bearing_values = []
            for (u, v), (x, y), c in product(
                mark_rectangle(origin),
                mark_rectangle(eye),
                (-radians(0.55), radians(0.55)),
            ):
                dx, dy = x - u, v - y
                theta = atan2(dy, dx) + c
                bearing_values.append(theta)
            lo, hi = min(bearing_values), max(bearing_values)
            checks = [lo, hi, *(p for p in (0, pi / 2, pi, 3 * pi / 2) if lo < p < hi)]
            pairs[letter].append([bounds([f(a) for a in checks]) for f in (cos, sin)])
    return pairs, {
        "marks_px": marks,
        "signed_grid_pitch_px": pitch,
        "angular_chart_padding_degrees": 0.55,
        "signed_one_piece_keys": count_plan_keys(rgb),
    }


def read_blobs(paths: dict[int, Path], variant: str) -> Record:
    marks = loads(MARKS.read_text())
    features: Record = {}
    facts: Record = {"source_roles": features, "ropes": {}}
    for role, path in sorted(paths.items()):
        digest = sha256(path.read_bytes()).hexdigest()
        locked = marks.get("image_hashes", {}).get(variant, {}).get(str(role))
        if locked is not None and digest != locked:
            raise ValueError("The RGB observations are tied to a different image.")
        with Image.open(path) as image:
            if image.mode != "RGB":
                raise ValueError("The released observation must be plain RGB.")
            rgb = np.array(image)
        detail = {"sha256": digest, "shape_px": list(rgb.shape[:2][::-1])}
        if role in (1, 2):
            name = "red" if role == 1 else "teal"
            grid = marks["floor_joints"][str(role)]
            refined = refine_floor(rgb, grid)
            floor_fit = read_floor(refined)
            p, q, transform = rope_endmarks(
                rgb, marks["approach_rois"][str(role)], name
            )
            slope = rope_slope(floor_fit, p, q)
            direction = unit_direction(slope, 1 if role == 1 else -1)
            facts["ropes"][name] = direction
            detail |= {
                "grid_px": grid,
                "refined_grout_marks_px": refined,
                "rope_centerline_marks_px": [p, q],
                "decoder": transform,
                "slope": list(slope),
                "fit_residual_m": floor_fit.calibration_residual,
            }
        elif role == 3:
            facts["weights"], detail["loads"] = classify_loads(
                rgb, marks["service_bays"]
            )
        else:
            facts["pairs"], detail["survey"] = survey_rays(rgb, marks["survey"])
        features[str(role)] = detail

    return facts
