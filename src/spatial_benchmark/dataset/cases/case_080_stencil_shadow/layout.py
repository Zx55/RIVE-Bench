"""Point-ring optics and three registered bay photographs."""

from copy import deepcopy
from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "stencil_shadow"
TITLE = "The stencil light"
QUERY = "all_of_square_in_moved_stencil_shadow"
QUESTION = "Move the point light to the empty socket on the rail. Which square will be entirely in the disc's shadow?"
OPTIONS = {
    "A": "The green square.",
    "B": "The ochre square.",
    "C": "The rust square.",
    "D": "The plum square.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
SOURCE = (1, 2, 3)
PUBLIC = (1, 2, 3, 4)
CONTROLS = tuple(base + i for base in (20, 30) for i in PUBLIC)
ROLE = {1: "stencil", 2: "shadow", 3: "samples", 4: "spare"}
BORDERS = {
    1: (36, 113, 1018, 650),
    2: (142, 33, 956, 714),
    3: (140, 28, 921, 714),
    4: (232, 153, 818, 604),
}
CAMERAS = {
    1: ((0, 0.25, 0.39), 1, 414),
    2: ((0.246, 0.154, 0.36), -1, 710),
    3: ((-0.657, 0.151, 0.36), -1, 721),
    4: ((0.09, 1.63, 0.40), 1, 919),
}


def geometry() -> Record:
    return deepcopy(WORLD)


def population(variant: str, i: int) -> str:
    if i >= 20:
        return {2: "smaller_disc", 3: "swapped_samples"}[i // 10]
    return "low_disc" if variant == "twin" else "base"


def sample_position(state: Record, key: str) -> list[float]:
    if state["swap_samples"]:
        key = {"A": "C", "C": "A"}.get(key, key)
    return WORLD["samples"][key]["center"]


def project(state: Record, light_x: float) -> tuple[float, float]:
    h = WORLD["lamp_height"]
    k = h / (h - state["height"])
    return k * state["disc_x"] + (1 - k) * light_x, k * state["radius"]


def view(index: int) -> View:
    role = index % 10
    eye, kind, _scale = CAMERAS[role]
    a, b, c = eye
    name = f"{population('base', index)}-{ROLE[role]}" if index > 10 else ROLE[role]
    return View(index, name, eye, (a, b, c + kind), 35)
