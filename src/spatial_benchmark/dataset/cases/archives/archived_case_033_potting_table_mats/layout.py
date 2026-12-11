"""Plan coordinates and geometric fits for the potting-table prototype."""

from dataclasses import dataclass
from math import hypot

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

SCALE = 0.62
RADIUS = 1.27
STOOL_RADIUS = 0.518
TABLE_Z = 0.905
LEG_X = 1.91
LEG_Y = 1.72
SHOE_WIDTH = 0.121
SHOE_TOP = 0.044
FOOT_MARK_INSET = 0.051
FOOT_MARK_HEIGHT = SHOE_TOP + 0.0028
RUG_THICKNESS = 0.013
RUG_HEIGHT = {"left": 0.012, "right": 0.025}
CENTER_BOSS_FACE = 0.00875
FLOOR_CAM_Z = 0.825
WORLDS = ("base", "without_left", "without_right", "without_table")
VIEWS = ("table", "left", "stool", "right", "oracle")
OPTIONS = {"A": "Amber", "B": "Teal", "C": "Burgundy", "D": "Slate"}
LABELS = {"base": "A", "without_left": "B", "without_right": "C", "without_table": "D"}
CAPTURE_WORLDS = {"base": "base", "twin": "without_left"}
CASE_ID = "potting_table_mats"
TITLE = "Potting table and floor mats"
QUESTION = "Which tray is directly above both floor mats across its whole base?"
QUERY = "which_tray_footprint_is_covered_by_both_mats"

CAMERAS = {
    "table": ((0, 0, 3.40), (0, 0, 0), 4.93 * SCALE, (1100, 1087)),
    "left": ((-1.66 * SCALE, 0, FLOOR_CAM_Z), (0, 0, 0), 4.65 * SCALE, (570, 1290)),
    "right": ((1.66 * SCALE, 0, FLOOR_CAM_Z), (0, 0, 0), 4.65 * SCALE, (570, 1290)),
    "stool": ((0, -0.18 * SCALE, 0.72), (0, 0, 0.41), 1.11 * SCALE, (805, 800)),
    "oracle": ((0, 0, 3.40), (0, 0, 0), 4.93 * SCALE, (1100, 1087)),
}


@dataclass(frozen=True)
class Tray:
    tint: str
    center: tuple[float, float]
    half: tuple[float, float]

    def reach(self, mat: tuple[float, float]) -> float:
        x, y = self.center
        hx, hy = self.half
        return hypot(abs(x - mat[0]) + hx, abs(y - mat[1]) + hy)

    def edges(self) -> tuple[tuple[float, float], tuple[float, float]]:
        x, y = self.center
        hx, hy = self.half
        return (x - hx, x + hx), (y - hy, y + hy)


TRAYS = (
    Tray("Amber", (0.0, 0.30), (0.35, 0.12)),
    Tray("Teal", (0.12, -0.35), (0.16, 0.13)),
    Tray("Burgundy", (-0.12, 0.95), (0.16, 0.13)),
    Tray("Slate", (0.0, 0.0), (0.474, 0.16)),
)


def layout(
    world: str,
) -> tuple[tuple[float, float], tuple[float, float], tuple[Tray, ...]]:
    green = (-0.8, -0.25 if world == "without_left" else 0.41)
    plum = (0.8, 0.85 if world == "without_right" else 0.19)
    if world == "without_table":
        a, b, c, d = TRAYS
        trays = (Tray("Slate", a.center, a.half), b, c, Tray("Amber", d.center, d.half))
    else:
        trays = TRAYS
    return green, plum, trays


def geometry() -> Record:
    def mm(v: float) -> int:
        return round(v * 1000 * SCALE)

    worlds = {}
    for world in WORLDS:
        left, right, trays = layout(world)
        by_name = {tray.tint: tray for tray in trays}
        worlds[world] = {
            "mats": {
                side: list(map(mm, (*center, RADIUS)))
                for side, center in (("left", left), ("right", right))
            },
            "trays": {
                letter: [list(map(mm, edge)) for edge in by_name[name].edges()]
                for letter, name in OPTIONS.items()
            },
            "answer": LABELS[world],
        }
    return {
        "worlds": worlds,
        "leg_centers_mm": [mm(LEG_X), mm(LEG_Y)],
        "stool_radius_mm": mm(STOOL_RADIUS),
    }


def view(index: int, role: str) -> View:
    eye, target, _, _ = CAMERAS[role]
    return View(index, role, eye, target, 45, role)
