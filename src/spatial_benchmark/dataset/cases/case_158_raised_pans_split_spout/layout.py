"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "raised_pans_split_spout"
TITLE = "Pans below a split spout"
QUERY = CASE_ID
QUESTION = "Which pans have an entry below their assigned supply outlet and a retaining lip below the overflow rim? Select all that apply. One or more may be correct."
OPTIONS = {"A": "Pan A", "B": "Pan B", "C": "Pan C", "D": "Pan D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "lower_east_track": (
        {
            "east": 6,
            "west": 5,
            "rim": 11,
            "datum": 2,
            "selector": 0,
            "Alevel": 5,
            "Abranch": 0,
            "Arail": 1,
            "Blevel": 4,
            "Bbranch": 1,
            "Brail": 2,
            "Clevel": 3,
            "Cbranch": 0,
            "Crail": 7,
            "Dlevel": 1,
            "Dbranch": 1,
            "Drail": 2,
        },
        "D",
    ),
    "swap_keyed_selector": (
        {
            "east": 9,
            "west": 5,
            "rim": 11,
            "datum": 2,
            "selector": 1,
            "Alevel": 5,
            "Abranch": 0,
            "Arail": 1,
            "Blevel": 4,
            "Bbranch": 1,
            "Brail": 2,
            "Clevel": 3,
            "Cbranch": 0,
            "Crail": 7,
            "Dlevel": 1,
            "Dbranch": 1,
            "Drail": 2,
        },
        "BD",
    ),
    "lower_b_entry": (
        {
            "east": 9,
            "west": 5,
            "rim": 11,
            "datum": 2,
            "selector": 0,
            "Alevel": 5,
            "Abranch": 0,
            "Arail": 1,
            "Blevel": 1,
            "Bbranch": 1,
            "Brail": 2,
            "Clevel": 3,
            "Cbranch": 0,
            "Crail": 7,
            "Dlevel": 1,
            "Dbranch": 1,
            "Drail": 2,
        },
        "ABD",
    ),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    receive = s[f"{i}level"] + s["datum"]
    supply = s["east"] if s[f"{i}branch"] == s["selector"] else s["west"]
    return (receive < supply, s[f"{i}rail"] + receive < s["rim"])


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
