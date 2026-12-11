"""Explicit fold transforms and local track paths for the original model railway."""

from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Plan = tuple[tuple[float, float], ...]
TABLE_Z = 0.94
SPAN = 1.10
HALF_WIDTH = 0.64
RAIL_GAUGE = 0.054
RAIL_RADIUS = 0.007
RAIL_HEIGHT = 0.023
HINGE_Z = TABLE_Z + RAIL_HEIGHT + RAIL_RADIUS
TIP_SETBACK = 0.0005
BOARD_TOP_SETBACK = 0.0015
BOARD_BOTTOM_SETBACK = 0.006
LATERAL_TOLERANCE_MM = 12
TIP_RULER_STEP_MM = 50
TIP_RULER_COUNT = 25
TIP_RULER_T = 1.052
MARK_T = (0.16, 0.94)
MARK_Y = (-0.617, 0.617)
VIEWS = ("overview", "west", "spare", "east", "oracle")
WORLDS = ("base", "without_west", "without_east", "without_overview")

CASE_ID = "folded_railway"
TITLE = "Fold-down model railway"
QUESTION = (
    "Which buildings would have a continuous rail route after both bridge leaves are lowered? "
    f"The rulers near the leaf tips have {TIP_RULER_STEP_MM} mm ticks. "
    f"At the join, the track centerlines must be less than {LATERAL_TOLERANCE_MM} mm "
    "apart sideways and turn by less than 10°."
)
QUERY = "which_buildings_have_a_continuous_rail_route"
OPTIONS = {
    "A": "Engine shed and mill",
    "B": "Station and mill",
    "C": "Engine shed and goods yard",
    "D": "Station and goods yard",
}
PAIRS = {
    "A": ("Engine shed", "Mill"),
    "B": ("Station", "Mill"),
    "C": ("Engine shed", "Goods yard"),
    "D": ("Station", "Goods yard"),
}
LABELS = {
    "base": "D",
    "without_west": "C",
    "without_east": "B",
    "without_overview": "C",
}
CAPTURE_WORLDS = {"base": "base", "twin": "without_west"}

CAMERAS = {
    "west": ((-1.62, -0.055, 1.59), (-SPAN, 0, 1.50), 1.55, (3150, 2766)),
    "east": ((1.62, 0.055, 1.59), (SPAN, 0, 1.50), 1.55, (3150, 2766)),
    "overview": ((0, 0, 1.255), (0, 0, TABLE_Z), 6.45, (1500, 555)),
    "spare": ((-0.43, 1.38, 2.65), (-0.34, 1.83, 0.88), 1.77, (970, 852)),
    "oracle": ((0, 0, 2.70), (0, 0, TABLE_Z), 6.45, (1500, 555)),
}


@dataclass(frozen=True)
class Leaf:
    side: int
    routes: tuple[Plan, Plan]

    def transform(
        self, t: float, y: float, height: float, *, flat: bool
    ) -> tuple[float, float, float]:
        if flat:
            return (self.side * (SPAN - t), y, TABLE_Z + height)
        return (self.side * (SPAN + TABLE_Z + height - HINGE_Z), y, HINGE_Z + t)


LEFT_BASE = Leaf(
    -1,
    (
        ((0.0, -0.36), (0.32, -0.36), (0.57, -0.46), (0.80, -0.42), (1.10, -0.30)),
        ((0.0, 0.35), (0.32, 0.35), (0.57, 0.11), (0.77, 0.1308), (1.10, 0.21)),
    ),
)
RIGHT_BASE = Leaf(
    1,
    (
        ((0.0, -0.36), (0.32, -0.36), (0.61, -0.46), (0.80, -0.426), (1.10, -0.30)),
        ((0.0, 0.35), (0.32, 0.35), (0.57, 0.36), (0.77, 0.2892), (1.10, 0.21)),
    ),
)


def alternate(side: int) -> Leaf:
    before_tip = 0.21 + side * 0.24 * 0.20
    return Leaf(
        side,
        (
            (
                (0.0, -0.36),
                (0.32, -0.36),
                (0.65, 0.01),
                (0.90, before_tip),
                (1.10, 0.21),
            ),
            ((0.0, 0.35), (0.32, 0.35), (0.73, 0.45), (1.10, 0.45)),
        ),
    )


def layout(world: str) -> tuple[Leaf, Leaf, tuple[str, str], tuple[str, str]]:
    west = alternate(-1) if world == "without_west" else LEFT_BASE
    east = alternate(1) if world == "without_east" else RIGHT_BASE
    west_terminals = (
        ("Station", "Engine shed")
        if world == "without_overview"
        else ("Engine shed", "Station")
    )
    return west, east, west_terminals, ("Mill", "Goods yard")


def tip(plan: Plan) -> list[int]:
    before, end = plan[-2:]
    slope = (end[1] - before[1]) / (end[0] - before[0])
    return [round(end[1] * 1000), round(slope * 1000)]


def geometry() -> Record:
    worlds = {}
    for tag in WORLDS:
        west, east, wn, en = layout(tag)
        worlds[tag] = {
            "terminals": {"west": list(wn), "east": list(en)},
            "tips": {
                "west": [tip(p) for p in west.routes],
                "east": [tip(p) for p in east.routes],
            },
            "paths": {
                side: [
                    [[round(v * 10_000) for v in pair] for pair in p]
                    for p in leaf.routes
                ]
                for side, leaf in (("west", west), ("east", east))
            },
            "answer": LABELS[tag],
        }
    return {
        "worlds": worlds,
        "options": {letter: list(pair) for letter, pair in PAIRS.items()},
        "hinge_mm": [round(SPAN * 1000), round(HINGE_Z * 1000)],
        "expansion_seam_mm": round(2 * TIP_SETBACK * 1000),
        "rail_radius_mm": round(RAIL_RADIUS * 1000),
        "lateral_tolerance_mm": LATERAL_TOLERANCE_MM,
        "tip_ruler_step_mm": TIP_RULER_STEP_MM,
        "maximum_turn_degrees": 10,
    }


def view(index: int, role: str) -> View:
    eye, target, _, _ = CAMERAS[role]
    return View(index, role, eye, target, 45, role)
