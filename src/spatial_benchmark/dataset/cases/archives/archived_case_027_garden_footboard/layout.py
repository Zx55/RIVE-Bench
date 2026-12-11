"""Finite walkable surfaces, detached-board controls, and camera film bounds."""

from copy import deepcopy
from json import loads
from math import cos, radians, sin, tan
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "garden_footboard"
TITLE = "The Garden's Removable Footboard"
QUERY = "reachable_destinations_after_board_removal"
QUESTION = (
    "If you remove the board in Image 2, which places can you still reach from the potting shed "
    "using continuous paths and footboards? Select all that apply."
)
OPTIONS = {
    "A": "The greenhouse.",
    "B": "The rose arbor.",
    "C": "The compost bay.",
    "D": "The herb beds.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
ROLE = {
    1: "west",
    2: "identity",
    3: "false_alignment",
    4: "marks",
    5: "decoy_board",
    6: "east",
}
SOURCE = (1, 2, 4, 6)
PUBLIC = (1, 2, 3, 4, 5, 6)
PRIVATE = (12, *(i * 10 + j for i in (2, 3, 4) for j in PUBLIC))
BORDERS = {
    1: (126, 13, 933, 738),
    2: (86, 315, 912, 566),
    4: (240, 316, 824, 515),
    6: (321, 211, 1058, 747),
}


def geometry() -> Record:
    return deepcopy(WORLD)


def population(variant: str, index: int) -> str:
    if index == 12:
        return "arbor_reference"
    if index // 10 in (2, 3, 4):
        return {2: "broken_arbor", 3: "connected_stub", 4: "swapped_pins"}[index // 10]
    return "herb_reference" if variant == "twin" else "base"


def removed(state: str) -> str:
    return {
        "herb_reference": "herbs",
        "arbor_reference": "arbor",
        "swapped_pins": "herbs",
    }.get(state, "main")


def local(board: Record, u: float, v: float, z: float) -> tuple[float, float, float]:
    x, y = board["center"]
    a = radians(board["heading"])
    return x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), z


def camera(index: int, state: str) -> Record:
    role = ROLE[index % 10]
    if role == "identity":
        board = WORLD["boards"][removed(state)]
        return {
            "position": local(board, 0.018, 0.512, -0.335),
            "look_at": local(board, -0.022, 0.180, -0.026),
            "vertical_fov": 78,
        }
    if role == "decoy_board":
        board = WORLD["boards"]["herbs"]
        return {
            "position": local(board, 0.018, 0.512, -0.335),
            "look_at": local(board, -0.338, 0.171, -0.060),
            "vertical_fov": 52,
        }
    return WORLD["cameras"][role]


def view(index: int) -> View:
    state = population("base", index)
    cam = camera(index, state)
    prefix = f"{state}-" if index > 10 else ""
    lens = 12 / tan(radians(cam["vertical_fov"]) / 2)
    return View(
        index,
        prefix + ROLE[index % 10],
        tuple(cam["position"]),
        tuple(cam["look_at"]),
        lens,
    )
