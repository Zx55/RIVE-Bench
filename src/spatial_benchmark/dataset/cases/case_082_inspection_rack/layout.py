"""Opaque screen order, empty-bed registration and finite peephole geometry."""

from copy import deepcopy
from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "inspection_rack"
TITLE = "The inspection rack"
QUERY = "visible_dot_from_peephole_after_first_screen_removal"
QUESTION = (
    "The dots and peephole are level with the slots. Which dot can you see "
    "through the brass peephole after removing the front screen?"
)
OPTIONS = {
    "A": "The yellow dot.",
    "B": "The purple dot.",
    "C": "The red dot.",
    "D": "The blue dot.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
SOURCE = (1, 2, 3, 4)
PUBLIC = (1, 2, 3, 4, 5)
PRIVATE = tuple(block + i for block in (20, 30, 40) for i in PUBLIC)
ROLE = {1: "near_edge", 2: "far_edge", 3: "prepared", 4: "bed", 5: "spare"}
SCALE = {1: 1170, 2: 1170, 3: 216, 4: 232, 5: 1170}
BORDERS = {
    1: (334, 111, 744, 714),
    2: (321, 111, 775, 714),
    3: (1, 238, 1078, 528),
    4: (293, 23, 790, 758),
    5: (334, 111, 744, 714),
}
PREP_X = {"red": -1.69, "blue": 0.0, "green": 1.63}


def geometry() -> Record:
    return deepcopy(WORLD)


def population(variant: str, index: int) -> str:
    if index >= 20:
        return {2: "swap_far", 3: "altered_slot", 4: "moved_eye"}[index // 10]
    return "swap_near" if variant == "twin" else "base"


def slots(name: str, state: Record) -> list[list[float]]:
    return (
        [[-0.203, 0.145]]
        if name == "blue" and state["slot_variant"]
        else WORLD["screens"][name]["slots"]
    )


def eye(state: Record) -> list[float]:
    return WORLD["other_eye"] if state["moved_eye"] else WORLD["eye"]


def pose(role: int) -> str:
    return "prepared" if role in (3, 4) else "installed"


def view(index: int) -> View:
    role = index % 10
    if role in (3, 4):
        a, b = (0, 2.731) if role == 3 else (-0.055, -0.118)
        origin, aim = (a, b, 2.63), (a, b, 0)
    else:
        x = {1: -0.696, 2: 0.729, 5: 1.784}[role]
        origin, aim = (x, -2.2, 1.486), (x, 0, 1.486)
    label = f"{population('base', index)}-{ROLE[role]}" if index > 10 else ROLE[role]
    return View(index, label, origin, aim, 35)
