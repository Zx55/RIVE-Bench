"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "tripod_feet_rotated_shelf"
TITLE = "Tripod feet on the service shelf"
QUERY = CASE_ID
QUESTION = "At which marked center can the seated stand put all three foot centers strictly on the shelf? Choose one."
OPTIONS = {"A": "Position A", "B": "Position B", "C": "Position C", "D": "Position D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "different_foot_spacing": (
        {
            "span": 6,
            "offset": 1,
            "turn": 1,
            "right": 11,
            "top": 11,
            "Ax": 2,
            "Ay": 3,
            "Bx": 8,
            "By": 6,
            "Cx": 1,
            "Cy": 9,
            "Dx": 9,
            "Dy": 9,
        },
        "A",
    ),
    "unrotated_seat": (
        {
            "span": 4,
            "offset": 3,
            "turn": 0,
            "right": 11,
            "top": 11,
            "Ax": 2,
            "Ay": 3,
            "Bx": 8,
            "By": 6,
            "Cx": 1,
            "Cy": 9,
            "Dx": 9,
            "Dy": 9,
        },
        "A",
    ),
    "shift_mark_b": (
        {
            "span": 4,
            "offset": 3,
            "turn": 1,
            "right": 11,
            "top": 11,
            "Ax": 2,
            "Ay": 3,
            "Bx": 1,
            "By": 6,
            "Cx": 4,
            "Cy": 4,
            "Dx": 9,
            "Dy": 9,
        },
        "C",
    ),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    x, y = (s[f"{i}x"], s[f"{i}y"])
    if s["turn"] == 0:
        dx, dy = ((0, s["span"]), (0, s["offset"]))
    else:
        dx, dy = ((-s["offset"], 0), (0, s["span"]))
    return (
        0 < x + dx[0] and x + dx[1] < s["right"],
        0 < y + dy[0] and y + dy[1] < s["top"],
    )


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
