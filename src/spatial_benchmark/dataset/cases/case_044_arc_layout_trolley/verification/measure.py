"""Read the trolley geometry from marked pixels and the shared square floor."""

from hashlib import sha256
from itertools import product
from json import loads
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    Band,
    FloorBounds,
    add,
    divide,
    multiply,
    subtract,
)

MARKS = Path(__file__).with_name("source_marks.json")
GRID_PITCH = 600
GRID_ORIGIN = (-42, -72)
Mark = list[int]


def mark_rectangle(mark: Mark) -> list[tuple[float, float]]:
    u, v, radius = mark
    return list(product((u - radius, u + radius), (v - radius, v + radius)))


def slope_at_line(floor_fit: FloorBounds, line: np.ndarray) -> tuple[Band, int]:
    """Back-project a horizontal marked line with a floor homography.

    Its floor line and the axle lie in intersecting horizontal planes of the
    same view plane, and therefore have the same direction.
    """
    a, b, c = line
    x = np.array([a, 0.0, 0.0, b, 0.0, 0.0, c, 0.0])
    y = np.array([0.0, a, 0.0, 0.0, b, 0.0, 0.0, c])
    ly = floor_fit.range_of(y)
    if ly[0] <= 0 <= ly[1]:
        raise ValueError(
            "The measured spindle direction can cross the signed Y denominator."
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


def axle_slope(floor_fit: FloorBounds, first: Mark, second: Mark) -> Band:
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
            "The signed spindle denominator changes across marked pixel corners."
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


def ground(floor_fit: FloorBounds, mark: Mark, padding: float = 0) -> tuple[Band, Band]:
    u, v, radius = mark
    x, y = floor_fit.ground_band([u, v], radius)
    origin_x, origin_y = floor_fit.tile_origin
    return add(x, (origin_x - padding, origin_x + padding)), add(
        y, (origin_y - padding, origin_y + padding)
    )


def integral(span: Band, factor: float = 1000) -> list[int]:
    return [floor(factor * span[0] - 1e-5), ceil(factor * span[1] + 1e-5)]


def read_blobs(paths: dict[int, Path], variant: str) -> Record:
    data = loads(MARKS.read_text())
    globals_: Record = {}
    pairs: Record = {}
    details: Record = {}
    for role, blob in sorted(paths.items()):
        row = data["views"][str(role)]
        marks = row["features"] | data["variant_overrides"].get(variant, {}).get(
            str(role), {}
        )
        payload = blob.read_bytes()
        digest = sha256(payload).hexdigest()
        expected = data.get("original_sha256", {}).get(variant, {}).get(str(role))
        if expected and digest != expected:
            raise ValueError(
                "The reviewed RGB pixel marks have a different original hash."
            )

        with Image.open(blob) as image:
            if image.size != (1600, 1344) or image.mode != "RGB":
                raise ValueError("Metrology requires the exact original RGB raster.")

        fit = read_floor(row["grid"])
        details[str(role)] = {
            "original_sha256": digest,
            "pixel_marks": {"grid": row["grid"], "features": marks},
            "nominal_grid_fit_residual_m": fit.calibration_residual,
        }
        if role in (1, 3):
            wheel = "teal" if role == 1 else "rust"
            s = axle_slope(fit, marks[f"{wheel}_end_left"], marks[f"{wheel}_end_right"])
            x, y = ground(fit, marks[f"{wheel}_contact"], padding=0.013)
            intercept = subtract(y, multiply(s, x))
            globals_[f"{wheel}Slope"] = integral(s)
            globals_[f"{wheel}Offset"] = integral(intercept)
            details[str(role)]["wheel_center_mm"] = [integral(x), integral(y)]
        else:
            for letter in "AB" if role == 2 else "CD":
                px, py = ground(fit, marks[f"pin_{letter}"], padding=0.004)
                qx, qy = ground(fit, marks[f"disc_{letter}"], padding=0.004)
                pairs[letter] = {
                    axis: integral(band)
                    for axis, band in zip(
                        ("px", "py", "qx", "qy"), (px, py, qx, qy), strict=True
                    )
                }
            details[str(role)]["registered_rivets_mm"] = {
                key: [integral(axis) for axis in ground(fit, marks[key], padding=0.007)]
                for key in ("spine_first", "spine_middle", "spine_last")
            }
            if role == 2:
                hx, hy = ground(fit, marks["handle"], padding=0.005)
                _, strip = ground(fit, marks["strip"], padding=0.005)
                globals_["handleX"], globals_["handleY"], globals_["stripY"] = map(
                    integral, (hx, hy, strip)
                )

    common = {}
    west = details["2"]["registered_rivets_mm"]
    east = details["4"]["registered_rivets_mm"]
    for name in west:
        overlap = [
            [max(a[0], b[0]), min(a[1], b[1])]
            for a, b in zip(west[name], east[name], strict=True)
        ]
        if any(lo > hi for lo, hi in overlap):
            raise ValueError("The marked rivets fail the common signed-frame check.")
        common[name] = overlap

    if (
        not common["spine_first"][1][1]
        < common["spine_middle"][1][0]
        < common["spine_last"][1][0]
    ):
        raise ValueError(
            "The two plan crops do not bind the same asymmetric spine order."
        )
    return {
        "globals": globals_,
        "pairs": pairs,
        "views": details,
        "common_spine_mm": common,
    }
