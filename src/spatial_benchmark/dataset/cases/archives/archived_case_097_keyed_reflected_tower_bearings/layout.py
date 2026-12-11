"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "keyed_reflected_tower_bearings"
TITLE = "Two registered bearing screens"
QUERY = CASE_ID
QUESTION = "Which marked heads, when seated in the working tower, point strictly into the allowed side of both bearing screens in the screen survey frame? Select all that apply. One or more may be correct."
OPTIONS = {"A": "Head A", "B": "Head B", "C": "Head C", "D": "Head D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "rotate_a_head": (
        {
            "Ax": 3,
            "Ay": 5,
            "Bx": 3,
            "By": 6,
            "Cx": 4,
            "Cy": 2,
            "Dx": 2,
            "Dy": -5,
            "mount": 1,
            "reverse": 1,
            "firstx": 1,
            "firsty": 0,
            "lastx": 0,
            "lasty": 1,
        },
        "ABC",
    ),
    "straight_key_seat": (
        {
            "Ax": -4,
            "Ay": 5,
            "Bx": 3,
            "By": 6,
            "Cx": 4,
            "Cy": 2,
            "Dx": 2,
            "Dy": -5,
            "mount": 0,
            "reverse": 1,
            "firstx": 1,
            "firsty": 0,
            "lastx": 0,
            "lasty": 1,
        },
        "A",
    ),
    "use_front_face_registration": (
        {
            "Ax": -4,
            "Ay": 5,
            "Bx": 3,
            "By": 6,
            "Cx": 4,
            "Cy": 2,
            "Dx": 2,
            "Dy": -5,
            "mount": 1,
            "reverse": 0,
            "firstx": 1,
            "firsty": 0,
            "lastx": 0,
            "lasty": 1,
        },
        "D",
    ),
    "invert_last_screen": (
        {
            "Ax": -4,
            "Ay": 5,
            "Bx": 3,
            "By": 6,
            "Cx": 4,
            "Cy": 2,
            "Dx": 2,
            "Dy": -5,
            "mount": 1,
            "reverse": 1,
            "firstx": 1,
            "firsty": 0,
            "lastx": 0,
            "lasty": -1,
        },
        "A",
    ),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    x, y = (s[f"{i}x"], s[f"{i}y"])
    if s["mount"]:
        x, y = (-y, x)
    if s["reverse"]:
        x = -x
    return (x * s["firstx"] + y * s["firsty"] > 0, x * s["lastx"] + y * s["lasty"] > 0)


def answer(s: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if all(checks(s, letter)))


def geometry() -> Record:
    common = _DATA["base_plates"]
    replace = _DATA["twin_plate_replacements"]
    changed = [replace.get(str(i), p) for i, p in enumerate(common)]
    return {
        "names": _DATA["names"],
        "worlds": {
            "base": {"witness": BASE, "answer": answer(BASE), "plates": common},
            "twin": {"witness": TWIN, "answer": answer(TWIN), "plates": changed},
        },
    }
