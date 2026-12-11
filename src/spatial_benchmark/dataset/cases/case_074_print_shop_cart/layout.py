"""Shared print-rack and cart geometry for the prototype."""

from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


@dataclass(frozen=True)
class Interval:
    lo: float
    hi: float

    @property
    def middle(self) -> float:
        return (self.lo + self.hi) / 2

    @property
    def length(self) -> float:
        return self.hi - self.lo


PANEL_DEPTHS = (-0.68, -0.20, 0.28)
PANEL_HALF_DEPTH = 0.022
PANEL_X = Interval(-1.0, 1.0)
PANEL_Z = Interval(0.37, 1.92)
BODY_X = Interval(1.21, 1.65)
BODY_Y = Interval(-1.13, -0.34)
HANDLE_X = Interval(0.72, 1.22)
HANDLE_Y = Interval(-0.52, -0.40)
HANDLE_Z = 0.72
SHORT_HANDLE_TIP = 1.075
RAISED_PANELS_Z = 0.45
WHEEL_X = (1.29, 1.57)
WHEEL_Y = (-1.01, -0.44)
WHEEL_RADIUS = 0.05
STOP_NEAR = 0.13
STOP_TRAVEL = STOP_NEAR - BODY_Y.hi
RAIL_END = -1.59

ORDERS = {
    "base": ("Orange", "Teal", "Cream"),
    "without_first": ("Teal", "Cream", "Orange"),
    "without_second": ("Cream", "Orange", "Teal"),
    "without_layout": ("Orange", "Teal", "Cream"),
    "without_height": ("Orange", "Teal", "Cream"),
}

PROTOTYPE_CAMERAS = ("overlap_first", "height", "overlap_second", "layout", "oracle")
LAYOUT_CAMERA = (-0.1, -0.49, 4.74)
LAYOUT_TARGET = (-0.1, -0.49, 0.30)

CASE_ID = "print_shop_cart"
QUERY = "which_panel_blocks_print_cart"
TITLE = "Print-shop drying rack"
QUESTION = (
    "Which panel would the cart's projecting side handle hit if you rolled the cart away from the white stop until its rear edge reaches the rail ends? "
    "Images 1 and 3 look inward from the same end of the rails, opposite the white stop."
    " Image 2 is a level orthographic side view, and Image 4 is an orthographic view straight down."
)
OPTIONS = {
    "A": "Orange panel",
    "B": "Teal panel",
    "C": "Cream panel",
    "D": "None of the panels",
}
STATES = {"base": "base", "twin": "without_first"}
LABELS = {
    "base": "A",
    "without_first": "B",
    "without_second": "C",
    "without_layout": "D",
    "without_height": "D",
}


def geometry() -> Record:
    def millimeters(low: float, high: float) -> list[int]:
        return [round(1000 * low), round(1000 * high)]

    return {
        "panel_bands": [
            millimeters(y - PANEL_HALF_DEPTH, y + PANEL_HALF_DEPTH)
            for y in PANEL_DEPTHS
        ],
        "panel_x": millimeters(PANEL_X.lo, PANEL_X.hi),
        "panel_z": millimeters(PANEL_Z.lo, PANEL_Z.hi),
        "body_x": millimeters(BODY_X.lo, BODY_X.hi),
        "body_y": millimeters(BODY_Y.lo, BODY_Y.hi),
        "handle_x": millimeters(HANDLE_X.lo, HANDLE_X.hi),
        "handle_y_outer": millimeters(HANDLE_Y.lo, HANDLE_Y.hi),
        "handle_y_center": round(1000 * (HANDLE_Y.hi - 0.02)),
        "handle_z_center": round(1000 * HANDLE_Z),
        "stop_y": round(1000 * STOP_NEAR),
        "travel": round(1000 * STOP_TRAVEL),
        "rail_end_y": round(1000 * RAIL_END),
        "orders": {variant: list(order) for variant, order in ORDERS.items()},
        "labels": LABELS,
    }


def view(view_id: int, name: str) -> View:
    camera = {
        "overlap_first": ((-4.98, -5.68, 4.698), (-0.98, -0.68, 1.347), 55),
        "overlap_second": ((-4.98, -5.20, 4.698), (-0.98, -0.20, 1.347), 55),
        "layout": (LAYOUT_CAMERA, LAYOUT_TARGET, 42),
        "height": ((3.0, -0.62, 0.98), (0.0, -0.62, 0.98), 55),
        "oracle": ((-2.65, -4.20, 2.86), (0.58, -0.32, 0.91), 41),
    }
    return View(view_id, name, *camera[name], name)
