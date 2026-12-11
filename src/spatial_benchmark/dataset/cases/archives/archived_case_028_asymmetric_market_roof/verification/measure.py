"""Measure the two roof slopes and the racks in the shared eave-post chart."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record


Span = tuple[float, float]
PIXEL_RADIUS = 4.0
WIDTH = 4800
WEST = 45
EAST = 4755
RATE_SCALE = 12000


def around(value: float) -> Span:
    return value - PIXEL_RADIUS, value + PIXEL_RADIUS


def subtract(a: Span, b: Span) -> Span:
    return a[0] - b[1], a[1] - b[0]


def add(a: Span, b: Span) -> Span:
    return a[0] + b[0], a[1] + b[1]


def multiply(a: Span, b: Span) -> Span:
    products = [left * right for left in a for right in b]
    return min(products), max(products)


def divide(a: Span, b: Span) -> Span:
    if b[0] <= 0:
        raise ValueError("The image anchors do not separate in the required direction.")
    return multiply(a, (1 / b[1], 1 / b[0]))


def outward(span: Span) -> list[int]:
    return [floor(span[0]), ceil(span[1])]


def chart_scale(anchors: list[float]) -> Span:
    left, right = map(around, anchors)
    return divide((EAST - WEST, EAST - WEST), subtract(right, left))


def eave(section: Record, side: str, mm_per_px: Span) -> Record:
    anchor0, anchor1 = map(around, section["eave_x"])
    (near_x, near_y), (far_x, far_y) = section[side]
    if side == "left":
        near_offset = add(
            (WEST, WEST), multiply(subtract(around(near_x), anchor0), mm_per_px)
        )
        travel_x = subtract(around(far_x), around(near_x))
    else:
        near_offset = add(
            (WIDTH - EAST, WIDTH - EAST),
            multiply(subtract(anchor1, around(near_x)), mm_per_px),
        )
        travel_x = subtract(around(near_x), around(far_x))

    slope = divide(subtract(around(near_y), around(far_y)), travel_x)
    rise = multiply(subtract(around(section["rail_top_y"]), around(near_y)), mm_per_px)
    intercept = subtract(rise, multiply(near_offset, slope))
    return {
        "intercept_mm": outward(intercept),
        "rate_num": outward(multiply(slope, (RATE_SCALE, RATE_SCALE))),
    }


def measure(marks: Record) -> Record:
    heights = marks["rack_heights"]
    side_scale = chart_scale(heights["eave_x"])
    section = marks["roof_section"]
    section_scale = chart_scale(section["eave_x"])

    plan = marks["floor_plan"]
    floor_scale = chart_scale(plan["borders_x"])
    origin = around(plan["borders_x"][0])
    racks = {}
    for letter, bounds in plan["rack_edges_x"].items():
        xf, xr = [
            outward(
                add((WEST, WEST), multiply(subtract(around(mark), origin), floor_scale))
            )
            for mark in bounds
        ]
        hh = multiply(
            subtract(around(heights["rail_top_y"]), around(heights["tops_y"][letter])),
            side_scale,
        )
        racks[letter] = {"left_mm": xf, "right_mm": xr, "height_mm": outward(hh)}

    return {
        "left": eave(section, "left", section_scale),
        "right": eave(section, "right", section_scale),
        "racks": racks,
    }
