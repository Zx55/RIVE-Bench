"""The metric cabinet layout and matched camera roles."""

from copy import deepcopy
from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "under_sink_drip"
TITLE = "Under-Sink Drip Plate"
QUERY = "vertical_catcher_of_plate_descent"
QUESTION = (
    "A drop starts at the center of the metal plate beneath the sink. "
    "It follows the steepest downhill line, then falls straight down from the edge. "
    "Which tub catches it? Choose one."
)
OPTIONS = {
    "A": "The green tub.",
    "B": "The blue tub.",
    "C": "The terracotta tub.",
    "D": "The cream tub.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
ROLE = {1: "front", 2: "spare", 3: "side", 4: "receivers"}
PRIMARY = (1, 2, 3, 4)
SOURCE = (1, 3, 4)
CONTROL = (11, 12, 13, 14, 21, 22, 23, 24)


def geometry() -> Record:
    return deepcopy(WORLD)


def view(index: int) -> View:
    name = ROLE[index % 10]
    camera = WORLD["cameras"][name]
    prefix = {0: "", 1: "width-control-", 2: "tub-control-"}[index // 10]
    return View(
        index,
        prefix + name,
        tuple(camera["position"]),
        tuple(camera["look_at"]),
        40.0,
    )


def population(variant: str, index: int) -> str:
    if index > 20:
        return "swap_tubs"
    if index > 10:
        return "reverse_width"
    return "reverse_depth" if variant == "twin" else "base"
