"""A roll-front shelf with two surveyed mounting stations."""

from copy import deepcopy
from json import loads
from math import cos, sin
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "stockroom_divider"
TITLE = "The stockroom divider"
QUERY = "max_forward_cartons_behind_roll_front"
QUESTION = "How many cartons like the sample fit in one forward-facing row behind the roll-front, with the fixed divider in place?"
OPTIONS = {"A": "Four.", "B": "Five.", "C": "Three.", "D": "Six."}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
SOURCE = (1, 2, 4)
PUBLIC = (1, 2, 3, 4)
CONTROLS = tuple(base + n for base in (20, 30) for n in PUBLIC)
ROLE = {1: "front", 2: "flange", 3: "neighbor", 4: "rail_map"}
SCALE = {1: 419, 2: 1393, 3: 1393, 4: 439}
BORDERS = {
    1: (43, 85, 1036, 692),
    2: (286, 114, 748, 681),
    3: (310, 116, 725, 681),
    4: (25, 196, 1045, 557),
}


def geometry() -> Record:
    return deepcopy(WORLD)


def pattern(rail: str, state: Record) -> str:
    original = WORLD["rails"][rail]["screw_pattern"]
    if not state["swap_studs"]:
        return original
    return "square" if original == "round" else "round"


def population(variant: str, index: int) -> str:
    if index >= 20:
        return {2: "wide_carton", 3: "swap_studs"}[index // 10]
    return "alt_divider" if variant == "twin" else "base"


def camera(
    role: int, state: Record
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    if role == 1:
        return (0, -2.9, 1.013), (0, -0.1, 1.013)
    if role == 4:
        return (0, 0.008, 2.67), (0, 0.008, 1.1)
    x = WORLD["rails"][state["installed"]]["x"] if role == 2 else WORLD["neighbor_x"]
    return (x + 0.131, 0.081, 1.083), (x + 0.131 - sin(0.30), 0.081, 1.083 + cos(0.30))


def view(number: int) -> View:
    role = number % 10
    world = population("base", number)
    eye, aim = camera(role, WORLD["worlds"][world])
    label = f"{world}-{ROLE[role]}" if number > 10 else ROLE[role]
    return View(number, label, eye, aim, 35)
