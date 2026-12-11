"""Enclose the hand-marked plan geometry and shared front-view heights."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record


Band = list[int]
SIDE_MM_PER_PIXEL = 4680 / 1152
SIDE_CENTER_HEIGHT = 820
SIDE_IMAGE_CENTER_Y = 525 / 2
PIXEL_RADIUS = 1.5


def height_at(pixel: float) -> Band:
    mm = SIDE_CENTER_HEIGHT + (SIDE_IMAGE_CENTER_Y - pixel) * SIDE_MM_PER_PIXEL
    uncertainty = PIXEL_RADIUS * SIDE_MM_PER_PIXEL
    return [floor(mm - uncertainty), ceil(mm + uncertainty)]


def width(span: list[float]) -> float:
    return span[1] - span[0]


def multiplier(from_plan: list[float], from_side: list[float]) -> tuple[float, float]:
    width_error = 2 * PIXEL_RADIUS
    lower = (
        SIDE_MM_PER_PIXEL
        * (width(from_side) - width_error)
        / (width(from_plan) + width_error)
    )
    upper = (
        SIDE_MM_PER_PIXEL
        * (width(from_side) + width_error)
        / (width(from_plan) - width_error)
    )
    return lower, upper


def end_points(
    positions: list[float], y_span: list[float], dimension_scale: tuple[float, float]
) -> list[Band]:
    y_center = sum(y_span) / 2
    extent = 2 * PIXEL_RADIUS
    result = []
    for pixel in positions:
        values = [
            factor * (y_center - pixel + residual)
            for factor in dimension_scale
            for residual in (-extent, extent)
        ]
        result.append([floor(min(values)), ceil(max(values))])
    return result


def measure(marks: Record) -> Record:
    side = marks["height"]
    upper = height_at(side["carrier_top"])
    deck = height_at(side["packing_deck"])
    feet = marks["feet"]
    feet_scale = multiplier(feet["width_px"], side["foot_width_px"])
    result = {
        "feet": end_points(
            feet["runner_edges_y_px"], feet["body_edges_y_px"], feet_scale
        ),
        "carrier": [upper[0] - deck[1], upper[1] - deck[0]],
        "ledge": height_at(side["ledge"]),
        "baskets": {},
    }
    for letter, plan in marks["receivers"].items():
        front = side["baskets"][letter]
        scale = multiplier(plan["width_px"], front["width_px"])
        rim = height_at(front["rim_y_px"])
        floor_band = height_at(front["floor_y_px"])
        result["baskets"][letter] = {
            "slots": end_points(
                plan["slot_edges_y_px"], plan["body_edges_y_px"], scale
            ),
            "rim": rim,
            "floor": floor_band,
            "nesting_depth": [rim[0] - floor_band[1], rim[1] - floor_band[0]],
        }
    return result
