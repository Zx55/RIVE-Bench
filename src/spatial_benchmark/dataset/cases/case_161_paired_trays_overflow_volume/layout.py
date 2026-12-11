"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "paired_trays_overflow_volume"
TITLE = "Keyed paired trays with unequal rims"
QUERY = CASE_ID
QUESTION = "Which tray setups have an entry below the first spill rim and spill between the two marked fill quantities? Water settles to the same level in the two linked trays before spilling. Select all that apply. One or more may be correct."
OPTIONS = {"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = _DATA["base_witness"]
TWIN = _DATA["twin_witness"]
CONTROLS = {
    "larger_tray_1": (BASE | {"area1": 7}, "A"),
    "higher_insert_pedestal": (TWIN, "ACD"),
    "higher_setup_d_entry": (BASE | {"Dentry": 13}, "A"),
    "lower_registered_volume_minimum": (BASE | {"lo": 13}, "ACD"),
}


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    cross = s[f"{i}basin"]
    mate = (cross + s["sleeve"]) % 4
    rim = min(s[f"rim{cross}"], s[f"rim{mate}"] + s["raised"])
    volume = s[f"area{cross}"] * rim + s[f"area{mate}"] * (rim - s["raised"])
    volume -= s[f"{i}insert"] * max(rim - s["pedestal"], 0)
    return (5 * s["lo"] < volume, volume < 5 * s["hi"], s[f"{i}entry"] < rim)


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
