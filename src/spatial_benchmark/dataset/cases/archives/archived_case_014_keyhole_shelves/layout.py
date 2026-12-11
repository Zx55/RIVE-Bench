"""Shelf levels and the signed translations required by the rear bracket openings."""

from dataclasses import dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


SIDE_STOP = 0.202
SHELF_WIDTH = 1.82
SHELF_DEPTH = 0.38
SCREW_X = 0.638
HEAD_RADIUS = 0.021
SHANK_RADIUS = 0.008
HOLE_RADIUS = 0.041
SLOT_HALF_HEIGHT = 0.013
INNER = HOLE_RADIUS - HEAD_RADIUS
OUTER = 0.024
TAIL = 0.015
RIVET_OFFSET = 0.196
BRACKET_DROP = 0.165

WORLDS = ("base", "without_left", "without_right", "without_overview")
VIEWS = ("overview", "left", "fascia", "right", "oracle")
CASE_ID = "keyhole_shelves"
TITLE = "Keyhole shelf release"
QUESTION = "Slide a shelf sideways, then pull it straight away from the wall, without turning it. Which shelf can come off?"
QUERY = "which_shelf_releases_after_common_translation"
OPTIONS = {"A": "Cedar", "B": "Birch", "C": "Ash", "D": "Walnut"}
LABELS = {
    "base": "B",
    "without_left": "A",
    "without_right": "D",
    "without_overview": "C",
}
CAPTURE_WORLDS = {"base": "base", "twin": "without_left"}

CAMERAS = {
    "overview": ((0, -2.8, 2.74), (0, 0, 1.155), 2.49, (1100, 894)),
    "left": ((-0.626, -2.3, 1.09), (-0.626, 0, 1.09), 1.695, (688, 1080)),
    "right": ((0.626, -2.3, 1.09), (0.626, 0, 1.09), 1.695, (688, 1080)),
    "fascia": ((0, -1.85, 2.715), (0, -0.28, 1.765), 1.98, (1080, 314)),
    "oracle": ((0.620, -2.3, 1.09), (0.620, 0, 1.09), 1.695, (688, 1080)),
}


@dataclass(frozen=True)
class Shelf:
    name: str
    top: float
    travel: tuple[float, float]

    def interval(self, limit: float) -> tuple[float, float]:
        return (
            max(max(self.travel) - limit, -SIDE_STOP),
            min(min(self.travel) + limit, SIDE_STOP),
        )


BASE = (
    Shelf("Cedar", 1.83, (0.102, 0.181)),
    Shelf("Birch", 1.44, (0.122, 0.130)),
    Shelf("Ash", 1.05, (0.126, -0.118)),
    Shelf("Walnut", 0.66, (0.174, 0.100)),
)


def layout(world: str) -> tuple[Shelf, ...]:
    cedar, birch, ash, walnut = BASE
    if world == "without_left":
        return (
            replace(cedar, travel=(0.177, 0.181)),
            replace(birch, travel=(0.060, 0.130)),
            ash,
            walnut,
        )
    if world == "without_right":
        return (
            cedar,
            replace(birch, travel=(0.122, 0.053)),
            ash,
            replace(walnut, travel=(0.174, 0.172)),
        )
    if world == "without_overview":
        return cedar, replace(birch, name="Ash"), replace(ash, name="Birch"), walnut
    return BASE


def geometry() -> Record:
    return {
        "worlds": {
            world: {
                "row_order": [s.name for s in layout(world)],
                "travel_mm": {
                    letter: [round(t * 1000) for t in shelf.travel]
                    for letter, name in OPTIONS.items()
                    for shelf in layout(world)
                    if shelf.name == name
                },
                "answer": LABELS[world],
            }
            for world in WORLDS
        },
        "side_stop_mm": round(SIDE_STOP * 1000),
        "head_radius_mm": round(HEAD_RADIUS * 1000),
        "opening_radius_mm": round(HOLE_RADIUS * 1000),
        "slot_half_height_mm": round(SLOT_HALF_HEIGHT * 1000),
    }


def view(index: int, role: str) -> View:
    eye, target, _, _ = CAMERAS[role]
    return View(index, role, eye, target, 45, role)
