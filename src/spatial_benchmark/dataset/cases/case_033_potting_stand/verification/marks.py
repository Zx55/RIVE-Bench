"""Independently fit circular contours in reviewed patches of the native RGBs."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import map_coordinates

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_033_potting_stand.verification.measure import (
    Point,
)

Array: TypeAlias = NDArray[np.float64]
Seed: TypeAlias = tuple[int, int, int]

# Approximate centers and radii were read by looking at the two native 1280 × 1000 images
# and their rendered alternate completions. The reader uses no projected world locations.
BOARD_RING_REGIONS = {
    "base": ((411, 475, 22), (615, 228, 22), (911, 509, 22)),
    "turned": ((398, 446, 22), (694, 727, 22), (900, 481, 22)),
    "clasp_shift": ((411, 475, 22), (615, 228, 22), (911, 509, 22)),
}
FEET_REGIONS = ((335, 183, 38), (894, 829, 38), (1020, 297, 38))
CLASP_REGIONS = {
    "base": (260, 525, 16),
    "turned": (260, 525, 16),
    "clasp_shift": (563, 867, 16),
}
POT_REGIONS = {
    "A": (1004, 187, 5),
    "B": (1020, 835, 5),
    "C": (282, 842, 5),
    "D": (282, 202, 5),
}
SLICES = np.linspace(0, 2 * np.pi, 72, endpoint=False)
CIRCLE_X = np.cos(SLICES)
CIRCLE_Y = np.sin(SLICES)


@dataclass(frozen=True)
class Mark:
    center: Point
    radius: Fraction
    median_edge_contrast: float
    support_fraction: float


def rgb(path: Path) -> Array:
    return np.asarray(Image.open(path).convert("RGB"), dtype=float)


def fit_circle(image: Array, witness: Seed, dark_interior: bool) -> Mark:
    x0, y0, radius0 = witness
    # Crop is wide enough to fit both sides of the circular edge and all allowed shifts.
    padding = radius0 + 9
    left, top = x0 - padding, y0 - padding
    local = image[top : y0 + padding + 1, left : x0 + padding + 1].mean(axis=2)
    candidates = []
    for dx, dy, dr in product(range(-2, 3), range(-2, 3), range(-2, 3)):
        x, y = padding + dx, padding + dy
        r = radius0 + dr
        cuts = []
        for offset in (-1.5, 1.5):
            along = r + offset
            sample = np.array([y + along * CIRCLE_Y, x + along * CIRCLE_X])
            cuts.append(map_coordinates(local, sample, order=1))
        diffs = cuts[1] - cuts[0] if dark_interior else cuts[0] - cuts[1]
        supported = float((diffs > 3).mean())
        contrast = float(np.median(diffs))
        candidates.append((contrast * supported, supported, contrast, dx, dy, r))
    _, support, contrast, dx, dy, radius = max(candidates)
    if contrast < 6 or support < 0.74:
        raise ValueError(
            f"The native RGB does not show a sufficiently complete circle at {witness}."
        )
    return Mark(
        (Fraction(x0 + dx), Fraction(y0 + dy)),
        Fraction(radius),
        round(contrast, 4),
        round(support, 4),
    )


def source_marks(
    table_path: Path, underside_path: Path, state: str
) -> tuple[list[Mark], list[Mark], Mark, dict[str, Mark]]:
    table, underside = rgb(table_path), rgb(underside_path)
    if table.shape != (1000, 1280, 3) or underside.shape != (1000, 1280, 3):
        raise ValueError("The native source-photo dimensions changed after annotation.")
    prints = [fit_circle(table, region, True) for region in BOARD_RING_REGIONS[state]]
    feet = [fit_circle(underside, region, True) for region in FEET_REGIONS]
    ring = fit_circle(underside, CLASP_REGIONS[state], False)
    vessels = {
        label: fit_circle(table, region, True) for label, region in POT_REGIONS.items()
    }
    return prints, feet, ring, vessels


def record(mark: Mark) -> Record:
    return {
        "xy_px": [float(coordinate) for coordinate in mark.center],
        "measured_radius_px": float(mark.radius),
        "median_rgb_edge_contrast": mark.median_edge_contrast,
        "fraction_supported_radial_angles": mark.support_fraction,
    }
