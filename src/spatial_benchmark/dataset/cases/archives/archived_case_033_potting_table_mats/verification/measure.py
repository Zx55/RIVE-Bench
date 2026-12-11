"""Recover both floor circles and the four tray bases with conservative mark bands."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import (
    FLOOR_CAM_Z,
    FOOT_MARK_HEIGHT,
    FOOT_MARK_INSET,
    LEG_X,
    LEG_Y,
    RUG_HEIGHT,
    RUG_THICKNESS,
    SCALE,
)

Band = tuple[float, float]
MARK_ERROR = 1.25
ARC_ERROR = 1.45

LEG_SPAN_X_MM = 2 * LEG_X * SCALE * 1000
LEG_SPAN_Y_MM = 2 * LEG_Y * SCALE * 1000
SCREW_SPAN_MM = 2 * (LEG_Y * SCALE - FOOT_MARK_INSET) * 1000


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def mul(a: Band, b: Band) -> Band:
    choices = [x * y for x in a for y in b]
    return min(choices), max(choices)


def div(a: Band, b: Band) -> Band:
    if b[0] <= 0:
        raise ValueError("The visible mat chart has no positive pixel scale.")
    return mul(a, (1 / b[1], 1 / b[0]))


def avg(a: Band, b: Band) -> Band:
    return mul(add(a, b), (0.5, 0.5))


def p(value: float, delta: float = MARK_ERROR) -> Band:
    return value - delta, value + delta


def exact(value: float) -> Band:
    return value, value


def outward(value: Band) -> list[int]:
    return [floor(value[0]), ceil(value[1])]


def table(marks: Record) -> Record:
    west_low, west_high = marks["shoe_centers"]["west"]
    east_low, east_high = marks["shoe_centers"]["east"]
    x_left, x_right = [
        avg(p(a[0]), p(b[0])) for a, b in ((west_low, west_high), (east_low, east_high))
    ]
    y_top, y_bottom = [
        avg(p(a[1]), p(b[1])) for a, b in ((west_high, east_high), (west_low, east_low))
    ]
    x_mid, y_mid = avg(x_left, x_right), avg(y_top, y_bottom)
    sx = div(sub(x_right, x_left), exact(LEG_SPAN_X_MM))
    sy = div(sub(y_bottom, y_top), exact(LEG_SPAN_Y_MM))
    return {
        letter: [
            outward(div(sub(p(left), x_mid), sx)),
            outward(div(sub(p(right), x_mid), sx)),
            outward(div(sub(y_mid, p(bottom)), sy)),
            outward(div(sub(y_mid, p(top)), sy)),
        ]
        for letter, (left, right, top, bottom) in marks["tray_edges_px"].items()
    }


def floor_mat(marks: Record, side: str) -> list[list[int]]:
    upper, lower = marks["inward_screws"]
    screw_scale = div(sub(p(lower[1]), p(upper[1])), exact(SCREW_SPAN_MM))
    floor_z = RUG_HEIGHT[side] + RUG_THICKNESS / 2
    lens_z = p(FLOOR_CAM_Z, 0.0006)
    layer_ratio = div(sub(lens_z, exact(FOOT_MARK_HEIGHT)), sub(lens_z, exact(floor_z)))
    mat_scale = mul(screw_scale, layer_ratio)
    ox = exact((marks["width_px"] - 1) / 2)
    oy = avg(p(lower[1]), p(upper[1]))
    u, v, radius = [p(mark, ARC_ERROR) for mark in marks["rim_circle_px"]]
    screw_x = avg(p(upper[0]), p(lower[0]))
    leg_x = exact((1 if side == "right" else -1) * LEG_SPAN_X_MM / 2)
    cx = add(leg_x, sub(div(sub(u, ox), mat_scale), div(sub(screw_x, ox), screw_scale)))
    cy = div(sub(oy, v), mat_scale)
    return [outward(cx), outward(cy), outward(div(radius, mat_scale))]


def measure(marks: Record) -> Record:
    return {
        "mats": {side: floor_mat(marks[side], side) for side in ("left", "right")},
        "trays": table(marks["table"]),
    }
