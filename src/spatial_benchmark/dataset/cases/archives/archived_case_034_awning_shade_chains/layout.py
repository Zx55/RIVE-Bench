"""Axle positions, matching loop details, and the closed-guard camera roles."""

from copy import deepcopy
from json import loads
from math import cos, sin
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "awning_shade_chains"
TITLE = "The awning-shade chains"
QUERY = "fabric_edge_motion_after_marked_chain_pull"
QUESTION = (
    "Each roller has its own non-slip chain and sleeve pattern. Pull the wooden grip straight down. "
    "Which fabric edge will move, and which way?"
)
OPTIONS = {
    "A": "The striped edge rises.",
    "B": "The plain edge lowers.",
    "C": "The striped edge lowers.",
    "D": "The plain edge rises.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
PUBLIC = (1, 2, 3, 4)
SOURCE = (1, 3, 4)
CONTROLS = tuple(base + n for base in (20, 30, 40) for n in PUBLIC)
ROLE = {1: "grip", 2: "spare", 3: "comparison", 4: "wraps"}
BORDERS = {
    1: (237, 34, 777, 735),
    2: (258, 37, 767, 552),
    3: (113, 6, 945, 743),
    4: (64, 11, 951, 713),
}
SCALE = {1: 1512, 2: 2100, 3: 602, 4: 602}


def geometry() -> Record:
    return deepcopy(WORLD)


def population(variant: str, view_id: int) -> str:
    if view_id >= 20:
        return {2: "swap_codes", 3: "swap_wrap", 4: "plain_up"}[view_id // 10]
    return "different_mark" if variant == "twin" else "base"


def code(roller: str, state: Record) -> str:
    base = WORLD["rollers"][roller]["code"]
    if not state["swap_codes"]:
        return base
    return "wide" if base == "paired" else "paired"


def winding(roller: str, state: Record) -> int:
    side = WORLD["rollers"][roller]["fabric_side"]
    return -side if state["swap_wrap"] == roller else side


def set_camera(
    index: int, state: Record
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    if index == 1:
        y = WORLD["rollers"][state["marked"]]["y"] - WORLD["drive_radius"]
        x, z, theta = 1.50, 1.085, 0.0
    elif index == 2:
        y = WORLD["rollers"]["plain"]["y"] + WORLD["drive_radius"]
        x, z, theta = 1.45, 1.30, 0.0
    elif index == 3:
        x, y, z, theta = 1.76, -0.009, 2.105, 0.0
    else:
        x, y, z, theta = 0.565, -0.039, 1.975, 0.072
    return (x, y, z), (x - cos(theta), y + sin(theta), z)


def view(index: int) -> View:
    row = index % 10
    kind = population("base", index)
    eye, aim = set_camera(row, WORLD["worlds"][kind])
    name = f"{kind}-{ROLE[row]}" if index > 10 else ROLE[row]
    return View(index, name, eye, aim, 35)
