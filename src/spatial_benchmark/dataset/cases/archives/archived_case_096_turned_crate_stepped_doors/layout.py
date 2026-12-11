"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "turned_crate_stepped_doors"
TITLE = "Crate clearances under stepped door lintels"
QUERY = CASE_ID
QUESTION = "Which doorway can the crate pass through by itself without touching either jamb or the lintel? Keep the orientation shown in the fitted cradle. Choose one."
OPTIONS = {"A": "Doorway A", "B": "Doorway B", "C": "Doorway C", "D": "Doorway D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "smaller_crate": (
        {
            "long": 4,
            "short": 4,
            "turn": 0,
            "Aw": 5,
            "Af": 2,
            "Ar": 10,
            "Bw": 8,
            "Bf": 7,
            "Br": 9,
            "Cw": 8,
            "Cf": 5,
            "Cr": 9,
            "Dw": 2,
            "Df": 2,
            "Dr": 5,
        },
        "A",
    ),
    "quarter_turn": (
        {
            "long": 6,
            "short": 3,
            "turn": 1,
            "Aw": 5,
            "Af": 2,
            "Ar": 10,
            "Bw": 8,
            "Bf": 7,
            "Br": 9,
            "Cw": 8,
            "Cf": 5,
            "Cr": 9,
            "Dw": 2,
            "Df": 2,
            "Dr": 5,
        },
        "A",
    ),
    "higher_c_floor_and_widened_b": (
        {
            "long": 6,
            "short": 3,
            "turn": 0,
            "Aw": 5,
            "Af": 2,
            "Ar": 10,
            "Bw": 8,
            "Bf": 3,
            "Br": 9,
            "Cw": 8,
            "Cf": 7,
            "Cr": 9,
            "Dw": 2,
            "Df": 2,
            "Dr": 5,
        },
        "B",
    ),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    wide, tall = (s["long"], s["short"]) if s["turn"] == 0 else (s["short"], s["long"])
    return (wide < s[f"{i}w"], tall + s[f"{i}f"] < s[f"{i}r"])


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
