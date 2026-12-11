"""World geometry for the two library storage-seat lids, in millimeters."""

from dataclasses import dataclass

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


@dataclass(frozen=True)
class Footprint:
    name: str
    x: tuple[int, int]
    y: tuple[int, int]


WIDTH = 2500
DEPTH = 900
LID_TOP = 552
LID_BOTTOM = 494
SEAM_FRONT = 670
SEAM_BACK = 1270
SEAM_HALF_GAP = 12
RUNNER_X = (370, 2300)
RUNNER_HEIGHT = 7
ITEMS = (
    Footprint("Blue striped tin", (1170, 1450), (105, 285)),
    Footprint("Wicker tray", (545, 815), (640, 825)),
    Footprint("Red book", (860, 1150), (315, 555)),
    Footprint("Green notebook", (1915, 2215), (450, 650)),
)

CASE_ID = "library_bay_lids"
TITLE = "Library bay seat lids"
QUERY = "which_item_bridges_two_lids"
QUESTION = "Which item rests across the straight seam between the two bench lids?"
OPTIONS = {
    letter: ITEMS[index].name
    for letter, index in zip("ABCD", (1, 2, 3, 0), strict=True)
}
OPTION_ITEMS = (ITEMS[1], ITEMS[2], ITEMS[3], ITEMS[0])
BASE = (SEAM_FRONT, SEAM_BACK)
TWIN = (SEAM_FRONT, SEAM_FRONT)
WITHOUT_FRONT = (SEAM_BACK, SEAM_BACK)


CAMERAS = {
    "front": ((0.77, -2.35, 1.70), (1.13, 0.33, 0.60), 32),
    "rear": ((1.20, 3.21, 1.57), (1.18, 0.58, 0.53), 34),
    "cabinet": ((2.60, -1.29, 0.88), (2.17, 0.07, 0.41), 60),
    "end": ((4.07, 0.45, 1.94), (1.19, 0.44, 0.55), 37),
    "oracle": ((1.25, 0.45, 3.76), (1.25, 0.45, 0.56), 38),
}


def geometry() -> Record:
    return {
        "surface_mm": {"width": WIDTH, "depth": DEPTH, "height": LID_TOP},
        "runner_mm": {"x": list(RUNNER_X), "thickness": RUNNER_HEIGHT},
        "half_gap_mm": SEAM_HALF_GAP,
        "base": {"seam_mm": list(BASE), "answer": "B"},
        "twin": {"seam_mm": list(TWIN), "answer": "A"},
        "without_front": {"seam_mm": list(WITHOUT_FRONT), "answer": "D"},
        "items": {
            letter: {"name": item.name, "x": list(item.x), "y": list(item.y)}
            for letter, item in zip(OPTIONS, OPTION_ITEMS, strict=True)
        },
    }


def view(view_id: int, name: str) -> View:
    location, center, lens = CAMERAS[name]
    return View(view_id, name, location, center, lens, name)
