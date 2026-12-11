"""The riser underside, counter imprints and valve-cap apron."""

from copy import deepcopy
from json import loads
from math import radians, tan
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "coffee_riser"
TITLE = "Coffee-station riser"
QUERY = "fully_beneath_restored_riser_opening"
QUESTION = (
    "Put the riser back on its foot marks by the sink. Which cap will sit completely beneath "
    "the opening in its base?"
)
OPTIONS = {
    "A": "The ochre cap.",
    "B": "The blue cap.",
    "C": "The plum cap.",
    "D": "The green cap.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
GEOMETRY = WORLD["riser"]
OPTIONS_FINISH = {
    "ochre": "ce9a48",
    "blue": "50768c",
    "plum": "895e84",
    "green": "6d9c6c",
}
STAND = (-1.452, 0.058, 1.281)
SOURCE = (1, 2)
PUBLIC = (1, 2, 3)
CONTROLS = (21, 22, 23)
ROLE = {1: "counter", 2: "underside", 3: "other_marks"}
BORDERS = {1: (56, 37, 1049, 707), 2: (77, 94, 992, 683), 3: (77, 61, 1007, 707)}


def geometry() -> Record:
    return deepcopy(WORLD)


def population(variant: str, index: int) -> str:
    if index > 20:
        return "opposite_cutout"
    return "turned_marks" if variant == "twin" else "base"


def cutout(angle: int) -> tuple[float, float, float, float]:
    x0, x1, y0, y1 = GEOMETRY["cutout"]
    return (-x1, -x0, -y1, -y0) if angle == 180 else (x0, x1, y0, y1)


def mark_centers(center: list[float], angle: int) -> list[tuple[float, float]]:
    x, y = center
    sign = -1 if angle == 180 else 1
    return [(x + sign * u, y + sign * v) for u, v in GEOMETRY["feet"]]


def tipped(x: float, y: float, height: float) -> tuple[float, float, float]:
    a, b, c = STAND
    return a + x, b + height, c - y


def view(index: int) -> View:
    role = index % 10
    if role == 2:
        eye, aim, lens = (
            (-1.47, -1.86, 1.30),
            (-1.454, 0.019, 1.282),
            12 / tan(radians(31) / 2),
        )
    else:
        x, y = (0.221, -0.058) if role == 1 else (2.33, -0.070)
        eye, aim, lens = (x, y, 3.03), (x, y, 0.960), 36
    name = ROLE[role]
    return View(
        index, f"opposite_cutout-{name}" if index > 20 else name, eye, aim, lens
    )
