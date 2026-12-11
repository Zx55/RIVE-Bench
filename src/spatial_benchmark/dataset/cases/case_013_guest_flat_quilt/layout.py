"""Exact geometry for the seven quilt observations and matching completions."""

from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from typing import Self

ROOT = Path(__file__).resolve().parent
ORIGINAL_HALF_MM = 1200
TRAY_HALF_MM = 600
Point2 = tuple[int, int]
Slats = tuple[str, str]
SlatSpans = tuple[Point2, Point2]
SLAT_SPANS: SlatSpans = ((-470, -115), (115, 470))
UPPER_SPANS: SlatSpans = ((-470, -115), (390, 515))


@dataclass(frozen=True)
class World:
    patch: Point2 = (840, 860)
    width_side: int = 1
    length_side: int = 1
    bay: int = 0
    headings: tuple[int, int] = (1, -1)
    across: Slats = ("A", "B")
    along: Slats = ("C", "D")
    upper_spans: SlatSpans = UPPER_SPANS

    def tray_point(self: Self) -> Point2:
        """Apply the two half-folds and recenter by translation only."""
        px, py = self.patch
        return (
            self.width_side * (abs(px) - TRAY_HALF_MM),
            self.length_side * (abs(py) - TRAY_HALF_MM),
        )

    def chest_point(self: Self) -> Point2:
        heading = self.headings[self.bay]
        x, y = self.tray_point()
        return heading * x, heading * y


BASE = World()
WORLDS = {
    "base": BASE,
    "omit-1": replace(BASE, patch=(360, 860)),
    "omit-2": replace(BASE, width_side=-1),
    "omit-3": replace(BASE, length_side=-1),
    "omit-4": replace(BASE, bay=1),
    "omit-5": replace(BASE, headings=(-1, -1)),
    "omit-6": replace(BASE, upper_spans=SLAT_SPANS),
    "omit-7": replace(BASE, along=("D", "C")),
}
BAYS = (-1170, 1170)
OTHER_SPAN = (-535, 535)
LANDMARKS = ((-648, -648), (648, -648), (-648, 648), (648, 648))
PATCH_MARGIN_MM = 60


def fold_point(point: Point2, index: int, side: int) -> Point2:
    """Fold toward the stationary half on one axis."""
    assert side in (-1, 1)
    u, v = point
    if index == 0:
        return side * abs(u), v
    assert index == 1
    return u, side * abs(v)


def exact(world: World) -> dict[str, object]:
    """Check the two exact isometries and every separate slat predicate."""
    first = fold_point(world.patch, 0, world.width_side)
    second = fold_point(first, 1, world.length_side)
    centered = (
        second[0] - world.width_side * TRAY_HALF_MM,
        second[1] - world.length_side * TRAY_HALF_MM,
    )
    assert centered == world.tray_point()
    assert all(
        abs(coordinate) + PATCH_MARGIN_MM <= TRAY_HALF_MM for coordinate in centered
    )
    x, y = world.chest_point()
    margins = {}
    layers = ((x, y, world.across, world.upper_spans), (y, x, world.along, SLAT_SPANS))
    for coord, cross, labels, spans in layers:
        for label, span in zip(labels, spans, strict=True):
            margins[label] = min(
                coord - span[0],
                span[1] - coord,
                cross - OTHER_SPAN[0],
                OTHER_SPAN[1] - cross,
            )

    return {
        "first_fold_mm": list(first),
        "second_fold_mm": list(second),
        "tray_mm": list(centered),
        "bay": world.bay,
        "heading": world.headings[world.bay],
        "chest_mm": [x, y],
        "signed_option_margins_mm": margins,
        "answer": "".join(sorted(name for name, value in margins.items() if value > 0)),
    }


def fold_trajectory_radius(span: int, cloth_mm: int = 4) -> int:
    """The upper sweep stays in the free-radius side of the fold station."""
    assert span > 0 and cloth_mm > 0
    return span + cloth_mm


def check_station() -> dict[str, object]:
    """Check authored conservative free spaces across the full half-turns."""
    radius = fold_trajectory_radius(ORIGINAL_HALF_MM)
    clearance = min(1550 - radius, 1800 - radius)
    assert clearance > 0
    assert Fraction(1300 - 1200, 2) > 0
    return {
        "half_span_mm": ORIGINAL_HALF_MM,
        "flexible_layer_mm": 4,
        "upper_sweep_radius_mm": radius,
        "minimum_clearance_in_each_station_mm": clearance,
        "pivot_axis_vertical_settling_allowance_mm": 4,
        "guide_clearance_per_side_mm": 50,
        "left_and_right_tray_wall_or_narrow_openings_mm": 1690 - 1300,
    }


EXPECTED = {
    "base": "D",
    "omit-1": "AD",
    "omit-2": "AD",
    "omit-3": "C",
    "omit-4": "AC",
    "omit-5": "AC",
    "omit-6": "BD",
    "omit-7": "C",
}
assert {key: exact(world)["answer"] for key, world in WORLDS.items()} == EXPECTED

SIZE = (1440, 1000)
SETUP = {
    1: (0.0, 4.1, "Guest bedroom"),
    2: (5.75, 4.1, "Craft room"),
    3: (5.75, -1.6, "Laundry alcove"),
}
HALL = (0.0, -2.4)
DECK = 0.88
BAY_X = (-1.17, 1.17)
STAGES = {
    1: "Unfolded on the board",
    2: "First hinged fold",
    3: "Second hinged fold",
    4: "Linen hall before docking",
    5: "Covered trays in the two bays",
    6: "Removable upper slats",
    7: "Lower crosswise slats",
}
OPTIONS = {s: f"Slat {s} in Photo {6 if s in 'AB' else 7}" for s in "ABCD"}
QUESTION = (
    "The quilt folds in the order shown in Photos 2 and 3, with each lifted half "
    "closing flat onto the other. Between folds and when loaded, it slides to the "
    "center without turning relative to the dark-pull end. It fills the square "
    "inside the covered tray, which goes to the chest at the end of its runner. "
    "Either tray may have been turned when parked.\n\n"
    "In that chest, which listed slats are directly below the center of the red "
    "patch? Check the layers separately, using the slat positions shown. A layer "
    "may have no listed slat below the center. Select all that apply. One or more "
    "may be correct."
)


def scene_layout() -> dict[str, object]:
    return {
        "rooms": {str(i): [x, y, name] for i, (x, y, name) in SETUP.items()},
        "hall": list(HALL),
        "angle_degrees_in_progress": 54,
        "inner_square_mm": 1200,
        "minimum_cover_clearance_mm": 24,
        "mode_guards": {
            "outer_long_mm": 1300,
            "outer_short_mm": 1260,
            "dock_short_mm": 1270,
        },
        "slat_spans_mm": [list(span) for span in SLAT_SPANS],
        "cross_span_mm": list(OTHER_SPAN),
        "bolt_xy_mm": [list(pt) for pt in LANDMARKS],
        "station_envelopes": check_station(),
        "deck_m": DECK,
        "worlds": {
            label: exact(world)
            | {
                "flat_patch_mm": list(world.patch),
                "width_side": world.width_side,
                "length_side": world.length_side,
                "headings": list(world.headings),
                "upper": list(world.across),
                "lower": list(world.along),
                "upper_spans_mm": [list(span) for span in world.upper_spans],
            }
            for label, world in WORLDS.items()
        },
    }


def capture_state(variant: str, view: int) -> tuple[int, str]:
    if view > 7:
        return view - 7, f"omit-{view - 7}"
    return view, "base" if variant == "base" else "omit-2"
