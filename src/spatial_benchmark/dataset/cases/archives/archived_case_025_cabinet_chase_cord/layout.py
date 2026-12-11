"""Metric cabinet, calibrated visible spans, and controlled camera geometry."""

from copy import deepcopy
from json import loads
from math import radians, tan
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "cabinet_chase_cord"
QUERY = "shortest_cord_between_chase_eyelets"
TITLE = "Eyelets Across the Cabinet Chase"
QUESTION = (
    "The scales are in centimeters. The brass eyelets sit in the same vertical plane down the open chase. "
    "Which is the shortest cord that reaches straight between their centers? Choose one."
)
OPTIONS = {"A": "1.25 m", "B": "1.55 m", "C": "0.95 m", "D": "1.95 m"}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
ROLE = {1: "front", 2: "deep_neighbor", 3: "side", 4: "shallow_neighbor", 5: "rear"}
SOURCE = (1, 3, 5)
PUBLIC = (1, 2, 3, 4, 5)
CONTROLS = (11, 12, 13, 14, 15, 21, 22, 23, 24, 25)


def geometry() -> Record:
    return deepcopy(WORLD)


def view(index: int) -> View:
    role = ROLE[index % 10]
    cam = WORLD["cameras"][role]
    adjust = role in {"rear", "shallow_neighbor"} and index >= 20
    shift = WORLD["controls"]["short_span"] - WORLD["outer_span"] if adjust else 0
    x, y, z = cam["position"]
    tx, ty, tz = cam["look_at"]
    lens = 12 / tan(radians(cam["vertical_fov"]) / 2)
    prefix = {0: "", 1: "shallow-rear-control-", 2: "short-span-control-"}[index // 10]
    return View(index, prefix + role, (x + shift, y, z), (tx + shift, ty, tz), lens)


def state(variant: str, index: int) -> str:
    if index >= 20:
        return "short_span"
    if index >= 10:
        return "shallow_rear"
    return "deep_front" if variant == "twin" else "base"
