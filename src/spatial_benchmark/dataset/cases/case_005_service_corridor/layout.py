"""Metric office layout and answer-changing cart assignments for case 004."""

from dataclasses import asdict, dataclass
from decimal import Decimal
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.layouts.indoor import (
    Box,
    FloorPlan,
    FramedOpening,
    Partition,
    Region,
)

STOCK_Y = -4.65
FLOOR_TILE = 0.30
CART_LENGTH = 0.92
CART_TOP = 1.13
PARKING_BARS = (-5.18, -4.12)


@dataclass(frozen=True)
class Cart:
    id: str
    x: float
    width: float
    loop: bool


CARTS = (
    Cart("cart-1", -0.68, 0.32, True),
    Cart("cart-2", 0.68, 0.64, False),
)
BADGES = {
    "base": {"yellow": "cart-1", "blue": "cart-2"},
    "twin": {"yellow": "cart-2", "blue": "cart-1"},
}
BRANCH_DOORS = {
    "kitchen": ("dispatch-kitchen", "kitchen-clearance", "utility-lobby"),
    "copy": ("dispatch-copy", "copy-elbow", "copy-clearance", "records-lobby"),
}


def opening_wall(
    name: str,
    span: tuple[float, float],
    line: float,
    center: float,
    width: float,
    axis: Literal["x", "y"] = "x",
) -> Partition:
    depth = (line - 0.07, line + 0.07)
    middle = Decimal(str(center))
    half = Decimal(str(width)) / 2
    edges = (float(middle - half), float(middle + half))
    gap = FramedOpening(edges, 0, 0, 2.15, depth)
    return Partition(name, axis, span, depth, gap)


PLAN = FloorPlan(
    regions=(
        Region("stockroom", ((-2.7, -8.28), (2.7, -1.8))),
        Region("dispatch", ((-2.7, -1.8), (2.7, 0.5))),
        Region("copy-room", ((-4.4, 0.5), (0.0, 3.7))),
        Region("kitchenette", ((0.0, 0.5), (4.4, 3.7))),
        Region("records-passage", ((-4.4, 3.7), (0.0, 5.7))),
        Region("utility-passage", ((0.0, 3.7), (4.4, 5.7))),
        Region("freight-lift-lobby", ((-4.4, 5.7), (4.4, 8.5))),
    ),
    partitions=(
        Partition("stockroom-back", "x", (-2.7, 2.7), (-8.35, -8.21)),
        Partition("stockroom-west", "y", (-8.28, 0.5), (-2.77, -2.63)),
        Partition("stockroom-east", "y", (-8.28, 0.5), (2.63, 2.77)),
        opening_wall("dispatch-throat", (-2.7, 2.7), -1.8, 0.0, 1.10),
        opening_wall("dispatch-copy", (-4.4, 0.0), 0.5, -1.08, 1.12),
        opening_wall("dispatch-kitchen", (0.0, 4.4), 0.5, 1.10, 1.12),
        Partition("west-wall", "y", (0.5, 8.5), (-4.47, -4.33)),
        Partition("east-wall", "y", (0.5, 8.5), (4.33, 4.47)),
        Partition("structural-core", "y", (0.5, 5.7), (-0.07, 0.07)),
        opening_wall("copy-elbow", (0.5, 3.7), -2.24, 2.56, 0.96, "y"),
        opening_wall("copy-clearance", (-4.4, 0.0), 3.7, -3.18, 0.86),
        opening_wall("kitchen-clearance", (0.0, 4.4), 3.7, 1.1, 0.48),
        opening_wall("records-lobby", (-4.4, 0.0), 5.7, -3.18, 1.10),
        opening_wall("utility-lobby", (0.0, 4.4), 5.7, 1.1, 1.10),
        Partition("lift-back-wall", "x", (-4.4, 4.4), (8.43, 8.57)),
    ),
    objects=(
        Box("rear-stock-shelf", (0, -8.02, 0.98), (4.70, 0.28, 1.96), "shelf"),
        Box("stock-west-shelf", (-2.50, -4.13, 0.94), (0.25, 1.46, 1.88), "shelf"),
        Box("stock-east-shelf", (2.50, -4.12, 0.94), (0.25, 1.42, 1.88), "shelf"),
        Box("copy-cabinet", (-4.02, 1.00, 0.51), (0.50, 1.38, 1.02), "cabinet"),
        Box("copier", (-1.86, 1.02, 0.58), (0.54, 0.68, 1.16), "copier"),
        Box("kitchen-counter", (2.88, 2.16, 0.47), (0.62, 2.38, 0.94), "counter"),
        Box("kitchen-fridge", (3.77, 1.02, 0.93), (0.70, 0.71, 1.86), "fridge"),
        Box("records-lockers", (-1.23, 4.74, 1.04), (0.56, 1.19, 2.08), "locker"),
        Box("utility-cabinet", (2.84, 4.88, 0.73), (0.60, 1.22, 1.46), "locker"),
        Box("lift-doors", (0, 8.38, 1.10), (1.65, 0.09, 2.20), "lift"),
        Box("copy-room-sign", (-0.28, 0.416, 1.57), (0.47, 0.025, 0.17), "copy-sign"),
        Box(
            "kitchenette-sign", (0.28, 0.416, 1.57), (0.47, 0.025, 0.17), "kitchen-sign"
        ),
        Box("copy-gate-sign", (-2.52, 3.615, 1.27), (0.46, 0.025, 0.18), "copy-sign"),
        Box(
            "kitchen-gate-sign",
            (1.63, 3.615, 1.27),
            (0.46, 0.025, 0.18),
            "kitchen-sign",
        ),
        Box("lift-sign", (0.0, 8.34, 2.46), (0.86, 0.025, 0.14), "lift-sign"),
        Box("lobby-console", (-3.72, 8.10, 0.44), (0.76, 0.44, 0.88), "console"),
    ),
)

# These loose props remain in recesses or against walls, clear of the swept paths.
CLUTTER = (
    Box("stock-paper-boxes", (-2.25, -5.96, 0.27), (0.55, 0.63, 0.54), "parcels"),
    Box("stock-loose-bin", (2.32, -5.61, 0.25), (0.43, 0.46, 0.50), "bin"),
    Box("dispatch-posters", (0.02, 0.410, 2.06), (0.69, 0.023, 0.42), "board"),
    Box("copy-bulletin", (-2.154, 1.56, 1.68), (0.024, 0.66, 0.52), "board"),
    Box("kitchen-bulletin", (2.02, 3.610, 1.64), (0.75, 0.027, 0.46), "board"),
    Box("lobby-bulletin", (-3.82, 8.338, 1.76), (0.68, 0.029, 0.54), "board"),
    Box("dispatch-parcels", (2.27, -0.98, 0.20), (0.55, 0.52, 0.40), "parcels"),
    Box("dispatch-bin", (-2.37, 0.16, 0.24), (0.34, 0.34, 0.48), "bin"),
    Box("copy-paper", (-3.98, 0.96, 1.09), (0.34, 0.54, 0.14), "papers"),
    Box("copy-recycle", (-4.09, 3.35, 0.23), (0.35, 0.36, 0.46), "bin"),
    Box("kitchen-coffee", (2.88, 1.45, 1.08), (0.34, 0.36, 0.28), "coffee"),
    Box("kitchen-cups", (2.88, 2.72, 1.02), (0.38, 0.46, 0.16), "cups"),
    Box("record-boxes", (-1.23, 4.81, 2.21), (0.51, 0.72, 0.26), "parcels"),
    Box("utility-bin", (3.91, 4.55, 0.27), (0.46, 0.44, 0.54), "bin"),
    Box("lobby-plant", (-4.04, 8.10, 0.57), (0.57, 0.57, 1.14), "plant"),
    Box("lobby-tray", (-3.72, 8.06, 0.95), (0.51, 0.30, 0.14), "papers"),
)


def geometry() -> Record:
    return PLAN.geometry() | {
        "cart_length": CART_LENGTH,
        "cart_top": CART_TOP,
        "parking_bars": PARKING_BARS,
        "stock_y": STOCK_Y,
        "tile_spacing": FLOOR_TILE,
        "carts": [asdict(cart) for cart in CARTS],
        "badges": BADGES,
        "branch_doors": BRANCH_DOORS,
        "background_props": [asdict(prop) for prop in CLUTTER],
    }
