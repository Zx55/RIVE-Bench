"""Metric geometry and camera configurations for the bakery transfer cabinet."""

from dataclasses import asdict, dataclass, replace
from itertools import combinations
import json
from typing import Self


from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[int, int]


@dataclass(frozen=True)
class Mouth:
    label: str
    left: int
    right: int
    near: int
    far: int

    def clearance(self: Self, point: Point) -> int:
        x, y = point
        return min(x - self.left, self.right - x, y - self.near, self.far - y)

    def disjoint(self: Self, other: Self) -> bool:
        return (
            self.right < other.left
            or other.right < self.left
            or self.far < other.near
            or other.far < self.near
        )


@dataclass(frozen=True)
class World:
    marked_intake: int
    discharge: tuple[Point, ...]
    mouths: tuple[Mouth, ...]

    def labels(self: Self) -> tuple[str, ...]:
        drop = self.discharge[self.marked_intake]
        return tuple(
            mouth.label for mouth in self.mouths if mouth.clearance(drop) > DROP_RADIUS
        )


ENTRY_X = (630, 1440, 2320, 3080)
ENTRY_Y = 150
LOW_HOOD_Y = 800
HIGH_HOOD_Y = 3430
GUIDE_HALF_WIDTH = 125
DROP_RADIUS = 25
GATE_RADIUS = 114
GATE_Z = 1080
TUB_RIM_Z = 740
RECEIVER_SUPPORTS = (
    ((170, 3420, 600), (290, 4690, GATE_Z - 3)),
    ((3310, 3420, 600), (3460, 4690, GATE_Z - 3)),
    ((290, 3420, 600), (3310, 3475, GATE_Z - 3)),
    ((290, 4560, 600), (3310, 4690, GATE_Z - 3)),
)
FRAME_BOLTS = ((261, 3490), (3339, 3490), (3339, 4660), (261, 4660))
OPTIONS = {
    "A": "Blue tub",
    "B": "Green tub",
    "C": "Amber tub",
    "D": "Red tub",
}
QUESTION = (
    "The loading channels stay on one deck and run to the release gates without "
    "joining or crossing. The green side rail is fixed. Only the gate plate was "
    "lifted for cleaning, and the frame, bolts, and tubs stayed fixed. With the plate "
    f"in place, drop a spherical piece {2 * DROP_RADIUS} mm across straight down from the center "
    "of the gate fed by the yellow sled's channel. Which tub opening can the whole "
    "piece pass through? Choose one."
)
BASE = World(
    marked_intake=1,
    discharge=((650, 4260), (1280, 4290), (2310, 3700), (3060, 4210)),
    mouths=(
        Mouth("A", 414, 1580, 4110, 4490),
        Mouth("B", 2775, 3285, 3990, 4450),
        Mouth("C", 1990, 2550, 3508, 3900),
        Mouth("D", 987, 1580, 3508, 3915),
    ),
)
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, marked_intake=3),
    "omit_2": replace(
        BASE,
        discharge=tuple(
            (x, 3710) if i == 1 else (x, y) for i, (x, y) in enumerate(BASE.discharge)
        ),
    ),
    "omit_3": replace(
        BASE,
        mouths=tuple(
            replace(mouth, label={"A": "C", "C": "A"}.get(mouth.label, mouth.label))
            for mouth in BASE.mouths
        ),
    ),
}
EXPECTED = {"base": "A", "omit_1": "B", "omit_2": "D", "omit_3": "C"}


def drop_sweep_gap(point: Point) -> int:
    x, y = point
    lo = (x - DROP_RADIUS, y - DROP_RADIUS, TUB_RIM_Z - DROP_RADIUS)
    hi = (x + DROP_RADIUS, y + DROP_RADIUS, GATE_Z + DROP_RADIUS)
    clearances = []
    for support_lower, support_upper in RECEIVER_SUPPORTS:
        clearances.append(
            max(
                max(a - d, c - b)
                for a, b, c, d in zip(lo, hi, support_lower, support_upper, strict=True)
            )
        )
    return min(clearances)


def verify_world(world: World) -> dict[str, object]:
    entry_spacing = min(right - left for left, right in zip(ENTRY_X, ENTRY_X[1:]))
    xs = tuple(point[0] for point in world.discharge)
    exit_spacing = min(right - left for left, right in zip(xs, xs[1:]))
    guide_clearance = min(entry_spacing, exit_spacing) - 2 * GUIDE_HALF_WIDTH

    # The affine part of each guide stays ordered by convex interpolation
    # of its inlet and gate x values. Each terminal segment then keeps x fixed.
    assert guide_clearance > 0
    assert all(y > HIGH_HOOD_Y + GATE_RADIUS for _, y in world.discharge)
    assert all(a.disjoint(b) for a, b in combinations(world.mouths, 2))
    assert {mouth.label for mouth in world.mouths} == set(OPTIONS)
    assert all(
        sum(mouth.clearance(point) > DROP_RADIUS for mouth in world.mouths) == 1
        for point in world.discharge
    )
    point = world.discharge[world.marked_intake]
    margins = {mouth.label: mouth.clearance(point) for mouth in world.mouths}
    winners = world.labels()
    assert len(winners) == 1
    assert margins[winners[0]] > GATE_RADIUS > DROP_RADIUS
    sweep_margin = min(drop_sweep_gap(gate) for gate in world.discharge)
    assert sweep_margin > 0

    return {
        "signed_edge_margin_mm": margins,
        "drop_center_mm": point,
        "minimum_enclosure_centerline_gap_mm": min(entry_spacing, exit_spacing),
        "minimum_guide_gap_mm": guide_clearance,
        "drop_radius_mm": DROP_RADIUS,
        "open_gate_radial_margin_mm": GATE_RADIUS - DROP_RADIUS,
        "minimum_fixed_support_sweep_gap_mm": sweep_margin,
        "winner_full_drop_margin_mm": margins[winners[0]] - DROP_RADIUS,
        "answer": winners[0],
    }


SIZE = (1400, 880)
SOURCE = (1, 2, 3)
PRIVATE = (11, 12, 13, 21, 22, 23, 31, 32, 33)
FILM = {
    1: ((1.800, 0.590, 5.50), 4.40, -4),
    2: ((1.800, 4.010, 6.20), 4.62, 176),
    3: ((1.800, 4.010, 5.75), 4.72, -13),
}


def world_name(variant: str, view: int) -> str:
    if view in SOURCE:
        return "base" if variant == "base" else "omit_2"
    if variant != "base" or view not in PRIVATE:
        raise ValueError(f"Unexpected view {variant}/{view}.")
    return f"omit_{view // 10}"


def camera(view: int) -> View:
    eye, _, _ = FILM[view % 10]
    return View(view, f"bakery_cabinet_{view:02d}", eye, (*eye[:2], 0.0), 45.0)


def geometry() -> Record:
    worlds = {}
    for key, world in WORLDS.items():
        checked = verify_world(world)
        if checked["answer"] != EXPECTED[key]:
            raise ValueError(f"Unexpected geometric outcome in {key}.")
        worlds[key] = asdict(world) | checked
    layout = {
        "entry_x_mm": ENTRY_X,
        "entry_y_mm": ENTRY_Y,
        "hood_span_y_mm": (LOW_HOOD_Y, HIGH_HOOD_Y),
        "guide_half_width_mm": GUIDE_HALF_WIDTH,
        "gate_radius_mm": GATE_RADIUS,
        "gate_z_mm": GATE_Z,
        "fixed_support_boxes_mm": RECEIVER_SUPPORTS,
        "mouth_rim_z_mm": TUB_RIM_Z,
        "bolt_centers_mm": FRAME_BOLTS,
        "chart_film": FILM,
        "worlds": worlds,
    }
    return json.loads(json.dumps(layout))
