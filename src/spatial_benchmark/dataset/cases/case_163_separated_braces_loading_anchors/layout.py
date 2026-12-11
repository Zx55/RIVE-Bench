"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "separated_braces_loading_anchors"
TITLE = "Two braces under the loading frame"
QUERY = CASE_ID
QUESTION = "Which setups use two distinct anchors with a combined marked rating above the load and fit between the platform stops? Include the marked total overhang. Select all that apply. One or more may be correct."
OPTIONS = {"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "move_a_near_foot_to_anchor_2": (BASE | {"Anear": 1}, "ACD"),
    "retime_far_mount": (TWIN, "ABD"),
    "reinforce_anchor_0": (BASE | {"anchor0": 11}, "BCD"),
    "move_d_stop": (BASE | {"Dspan": 8}, "C"),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    p = (s[f"{i}near"] + s["index"]) % 4
    q = (s["order"] - s[f"{i}far"]) % 4
    width = s[f"{i}pad"] + s["overhang"]
    return (
        p != q,
        s["weight"] < s[f"anchor{p}"] + s[f"anchor{q}"],
        width < s[f"{i}span"],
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
