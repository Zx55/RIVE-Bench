"""Rectify measured track centers using the tip rulers and trim fasteners."""

from functools import partial
from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.archives.archived_case_030_folded_railway.layout import (
    MARK_T,
    TIP_RULER_STEP_MM,
    TIP_SETBACK,
)

Interval = tuple[float, float]
PIXEL_ALLOWANCE = 3
RULER_MARK_INDEX = 11
Y_DISTANCE = 2 * RULER_MARK_INDEX * TIP_RULER_STEP_MM
T_DISTANCE = 1000 * (MARK_T[1] - MARK_T[0])


def add(a: Interval, b: Interval) -> Interval:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Interval, b: Interval) -> Interval:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Interval, b: Interval) -> Interval:
    products = [x * y for x in a for y in b]
    return min(products), max(products)


def div(a: Interval, b: Interval) -> Interval:
    if b[0] <= 0 <= b[1]:
        raise ValueError("The two visible anchor stations are unresolved.")
    return mul(a, (1 / b[1], 1 / b[0]))


def average(a: Interval, b: Interval) -> Interval:
    return mul(add(a, b), (0.5, 0.5))


def pixel(value: float, allowance: float) -> Interval:
    return value - allowance, value + allowance


def band(value: Interval, scale: float = 1) -> list[int]:
    return [floor(value[0] * scale), ceil(value[1] * scale)]


def rectify(marks: Record, pixel_allowance: float = PIXEL_ALLOWANCE) -> list[Record]:
    mark_band = partial(pixel, allowance=pixel_allowance)
    low, high = marks["trim"]["ochre"], marks["trim"]["turquoise"]
    x_low, x_high = [
        average(mark_band(edge[0][0]), mark_band(edge[1][0])) for edge in (low, high)
    ]
    y_lower, y_upper = [
        average(mark_band(low[station][1]), mark_band(high[station][1]))
        for station in (0, 1)
    ]
    (low_x, low_y), (zero_x, _), (high_x, high_y) = marks["ruler"]
    if abs(zero_x - (high_x + low_x) / 2) > 2 * pixel_allowance:
        raise ValueError(
            "The center index is inconsistent with the two visible ruler marks."
        )

    # Use the known ruler pitch across the leaf and register the origin at the
    # rail-head plane using the two flanking screws.
    origin_x = average(x_low, x_high)
    scale_x = div(sub(mark_band(high_x), mark_band(low_x)), (Y_DISTANCE, Y_DISTANCE))
    shear_y = div(sub(mark_band(high_y), mark_band(low_y)), (Y_DISTANCE, Y_DISTANCE))
    scale_t = div(sub(y_upper, y_lower), (T_DISTANCE, T_DISTANCE))

    tips = []
    for pair in marks["tracks"]:
        (x1, row1), (x2, row2), (cap_x, _) = pair
        # Both scanlines share the same frame origin, which cancels in the difference.
        run = div(sub(mark_band(x1), mark_band(x2)), scale_x)
        projected_rise = sub(mark_band(row1), mark_band(row2))
        rise = div(sub(projected_rise, mul(run, shear_y)), scale_t)
        slope = div(run, rise)
        lateral = div(sub(mark_band(cap_x), origin_x), scale_x)
        setback = 1000 * TIP_SETBACK
        tip = add(lateral, mul(slope, (setback, setback)))
        tips.append({"lateral_mm": band(tip), "slope_per_mille": band(slope, 1000)})
    return tips
