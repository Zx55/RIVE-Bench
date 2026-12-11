"""Shared scene, exact swing geometry, and camera definitions."""

from copy import deepcopy
from json import loads
from math import radians, tan
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "laundry_door_swing"
TITLE = "Two Utility Doors"
QUERY = "first_object_in_door_sweep"
QUESTION = (
    "If you try to open the laundry-room door to a right angle with the hall wall, "
    "what will it hit first? Choose one."
)
OPTIONS = {
    "A": "The wicker hamper.",
    "B": "The wooden stool.",
    "C": "The coat stand.",
    "D": "Nothing before it reaches a right angle.",
}
WORLD = loads(Path(__file__).with_name("world.json").read_text())
CAMERAS = {1: "laundry", 2: "low_leaf", 3: "hall", 4: "side_entry"}
SOURCE = (1, 3)
PUBLIC = (1, 2, 3)
ROOM_CONTROL = (11, 12, 13)


def geometry() -> Record:
    return deepcopy(WORLD)


def view(index: int) -> View:
    role = index % 10
    name = CAMERAS[role]
    camera = WORLD["cameras"][name]
    shift = 2.5 if index == 11 else 0.0
    x, y, z = camera["position"]
    tx, ty, tz = camera["look_at"]
    eye = (x + shift, y, z)
    aim = (tx + shift, ty, tz)
    lens = 12 / tan(radians(camera["vertical_fov"]) / 2)
    return View(index, f"room-control-{name}" if index > 10 else name, eye, aim, lens)
