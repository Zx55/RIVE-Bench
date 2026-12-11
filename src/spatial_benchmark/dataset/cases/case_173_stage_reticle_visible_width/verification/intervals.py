"""Bound the visible span from continuous raster readings of the three plates."""

from fractions import Fraction
from math import ceil, floor

from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import RADIUS_PX
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.layout import (
    PERMUTATION,
)
from spatial_benchmark.verification.lean.terms import theorem

Interval = tuple[Fraction, Fraction]
SCALE = 10**6


def reticle_calibration(
    image: Image.Image, markers: Record
) -> tuple[Interval, Interval, list[int]]:
    """Measure the strip at its marked row against both visible rulers."""
    right, row = markers["reticle"][0]
    x_start, x_stop = (markers[key][0][0] for key in ("x2a", "x2b"))
    y_start, y_stop = (markers[key][0][1] for key in ("y2a", "y2b"))
    left_edges = []
    for y in range(round(row) - 1, round(row) + 2):
        stripe = [
            x
            for x in range(ceil(x_start), floor(right))
            if is_strip(image.getpixel((x, y)))
        ]
        if not stripe or max(stripe) < right - 15:
            raise ValueError("Cannot locate the calibration strip next to its marker.")
        left_edges.append(min(stripe))

    def span(low: float, high: float, pitch: float, units: int) -> Interval:
        error = 2 * RADIUS_PX
        return (
            units * Fraction(str(low - error)) / Fraction(str(pitch + error)),
            units * Fraction(str(high + error)) / Fraction(str(pitch - error)),
        )

    depth = span(y_start - row, y_start - row, y_start - y_stop, 11)
    width = span(right - max(left_edges), right - min(left_edges), x_stop - x_start, 12)
    return depth, width, left_edges


def is_strip(color: tuple[int, int, int]) -> bool:
    red, green, blue = color
    return green - red > 20 and blue - red > 10


def projected_widths(measurements: Record, plane: Interval) -> dict[str, Interval]:
    def read(key: str) -> Interval:
        low, high = (Fraction(str(v)) for v in measurements[key]["grid_interval"])
        # The raster receipt displays each endpoint rounded to six decimal places.
        return low - Fraction(1, SCALE), high + Fraction(1, SCALE)

    def project(edge: str, depth: str) -> Interval:
        distances = read(depth)
        if distances[0] <= 0:
            raise ValueError(f"Cannot project {edge} through a nonpositive depth.")
        corners = [x / d for x in read(edge) for d in distances]
        return min(corners), max(corners)

    window_lo = project("windowLo", "windowDep")
    window_hi = project("windowHi", "windowDep")
    panel_lo = project("panelLo", "panelDep")
    panel_hi = project("panelHi", "panelDep")
    widths = {}
    for banner, option in zip("ABCD", PERMUTATION, strict=True):
        left = project(f"lo{banner}", f"dep{banner}")
        right = project(f"hi{banner}", f"dep{banner}")
        clipped_lo = tuple(map(max, left, window_lo))
        clipped_hi = tuple(map(min, right, window_hi))
        # One visible part can remain on either side of the panel. Each term
        # grows with its right endpoint and shrinks with its left endpoint.
        low = max(0, min(clipped_hi[0], panel_lo[0]) - clipped_lo[1]) + max(
            0, clipped_hi[0] - max(clipped_lo[1], panel_hi[1])
        )
        high = max(0, min(clipped_hi[1], panel_lo[1]) - clipped_lo[0]) + max(
            0, clipped_hi[1] - max(clipped_lo[0], panel_hi[0])
        )
        # The depth of the reticle plane scales every edge in the same way.
        widths[option] = (plane[0] * low, plane[1] * high)

    return widths


def width_receipt(evidence: Record, image: Image.Image) -> Record:
    depth, reticle, left_edges = reticle_calibration(
        image, evidence["visual"]["2"]["markers"]
    )
    widths = projected_widths(evidence["measurement"], depth)

    def scaled(interval: Interval) -> list[int]:
        return [floor(SCALE * interval[0]), ceil(SCALE * interval[1])]

    return {
        "units_per_width": SCALE,
        "width_by_option": {option: scaled(widths[option]) for option in "ABCD"},
        "reticle_width": scaled(reticle),
        "reticle_depth": scaled(depth),
        "reticle_left_columns": left_edges,
    }


def width_theorems(answers: dict[str, str], evidence: Record) -> list[str]:
    declarations = []
    for variant, answer in answers.items():
        bounds = evidence[variant]["continuous_width"]
        reticle_low, reticle_high = bounds["reticle_width"]
        for option, (low, high) in bounds["width_by_option"].items():
            accepted = option in answer
            if (accepted and low <= reticle_high) or (
                not accepted and high > reticle_low
            ):
                raise ValueError(
                    f"{variant} option {option} has unresolved width bounds "
                    f"{(low, high)} versus {(reticle_low, reticle_high)}."
                )
            verdict = "r < w" if accepted else "w ≤ r"
            declarations.append(
                theorem(
                    f"reticle_{variant}_{option.lower()}_continuous",
                    f"∀ (w r : Int), {low} ≤ w → w ≤ {high} → "
                    f"{reticle_low} ≤ r → r ≤ {reticle_high} → {verdict}",
                    "by\n  omega",
                )
            )
    return declarations
