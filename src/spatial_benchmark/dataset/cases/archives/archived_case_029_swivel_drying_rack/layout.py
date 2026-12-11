"""The parked positions and three independent observation roles."""

from copy import deepcopy
from json import loads
from math import radians, tan
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "swivel_drying_rack"
TITLE = "The Swiveling Drying Rack"
QUERY = "closest_wall_hook_after_rack_parks"
QUESTION = (
    "The coral peg in Images 1 and 2 is fixed to one rack. The upper rack swung toward "
    "the right of Image 2 and the lower rack toward the left. Which wall hook will be "
    "closest to the peg when its rack is parked?"
)
OPTIONS = {
    "A": "The far-right hook.",
    "B": "The inner-left hook.",
    "C": "The far-left hook.",
    "D": "The inner-right hook.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
PIVOT = WORLD["pivot_xy"]
ROLE = {1: "before", 2: "after", 3: "front", 4: "spare"}
SOURCE = (1, 2, 3)
PUBLIC = (1, 2, 3, 4)
CONTROLS = tuple(block + role for block in (20, 30) for role in PUBLIC)
BORDERS = {
    1: (70, 2, 1002, 683),
    2: (70, 2, 1002, 683),
    3: (19, 119, 1038, 623),
    4: (265, 186, 706, 572),
}


def geometry() -> Record:
    return deepcopy(WORLD)


def state(variant: str, index: int) -> str:
    if index >= 20:
        return {2: "changed_after", 3: "reverse_stops"}[index // 10]
    return "changed_before" if variant == "twin" else "base"


def phase(index: int) -> str:
    return "after" if index % 10 == 2 else "before"


def turn(arm: str, pose: str) -> tuple[float, float]:
    return tuple(WORLD["turn"][arm]) if pose == "after" else (1, 0)


def local(
    u: float, v: float, z: float, turn_cs: tuple[float, float]
) -> tuple[float, float, float]:
    cosine, sine = turn_cs
    return PIVOT[0] + u * cosine + v * sine, PIVOT[1] - v * cosine + u * sine, z


def peg(population: str, pose: str) -> tuple[float, float, float]:
    w = WORLD["worlds"][population]
    owner = w["owner"]
    u, v = w["socket"]
    z = WORLD["rack_height"][owner] + WORLD["clip_top_offset"]
    rotation = (
        (0, w.get("park", WORLD["park"])[owner])
        if pose == "park"
        else turn(owner, pose)
    )
    return local(u, v, z, rotation)


def view(index: int) -> View:
    role = index % 10
    name = ROLE[role]
    if role in (1, 2):
        eye, aim, lens = (0, -0.746, 3.10), (0, -0.746, 0), 35.0
    elif role == 3:
        eye, aim, lens = (0, -1.035, 0.897), (0, -0.193, 0.357), 35.0
    else:
        eye, aim, lens = (
            (-1.50, -1.15, 1.24),
            (-1.38, -0.37, 0.902),
            12 / tan(radians(35) / 2),
        )
    if index > 10:
        name = f"{state('base', index)}-{name}"
    return View(index, name, eye, aim, lens)
