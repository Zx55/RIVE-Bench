"""Translate shared-scale height changes to signed integer bands."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import LANTERN_LEVELS, OPTIONS

ANCHOR_SPAN_MM = round((LANTERN_LEVELS[1] - LANTERN_LEVELS[0]) * 1000)
JOINT_ERROR_PX = 1.05
COLLAR_ERROR_PX = 1.1


def measure(marks: Record) -> Record:
    names = marks["plan"]["names_by_color"]
    result = {}
    for role in ("first", "second"):
        frame = marks[role]
        hi, lo = frame["lantern"]["collars_px"]
        span = lo - hi
        scale = (
            ANCHOR_SPAN_MM / (span + 2 * COLLAR_ERROR_PX),
            ANCHOR_SPAN_MM / (span - 2 * COLLAR_ERROR_PX),
        )
        values = {}
        for color, points in frame["fascia_pixels"].items():
            step_bands = []
            for first, second in zip(points, points[1:]):
                delta = first - second
                centers = (delta - 2 * JOINT_ERROR_PX, delta + 2 * JOINT_ERROR_PX)
                possibilities = [pixels * q for pixels in centers for q in scale]
                step_bands.append([floor(min(possibilities)), ceil(max(possibilities))])
            values[names[color]] = step_bands
        result[role] = values

    return {
        letter: {role: result[role][name] for role in result}
        for letter, name in OPTIONS.items()
    }
