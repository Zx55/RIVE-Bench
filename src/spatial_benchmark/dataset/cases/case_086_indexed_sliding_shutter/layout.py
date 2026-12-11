"""A single rigid translation with two repeating observations."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "indexed_sliding_shutter"
TITLE = "Indexed shutter rail"
QUERY = "which_guide_holes_reach_an_opening"
QUESTION = (
    "The two indicator strips and the cover are fixed to one leaf, locked at one detent. "
    "At HOME, a colored tooth on each strip lines up with its blue mark. The installed views show the same position. Which marked holes accept a straight "
    "probe normal to the cover? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Hole {k}" for k in "ABCD"}
CORE = (1, 2, 3, 4, 5)
VIEWS = (*CORE, 6)
K = 0.22
ROLES = {
    1: "Orange installed strip",
    2: "Turquoise installed strip",
    3: "Empty guide rail and stops",
    4: "Cover at its home reference",
    5: "Fixed probe guide",
    6: "Spare yellow calibration ruler",
}
CONTROLS = {
    "21": "twin",
    "32": "other_phase",
    "43": "long_rail",
    "54": "other_cutouts",
    "65": "other_guides",
}


def answer(w: Record) -> str:
    moved = {index + w["shift"] for index in w["cutouts"]}
    return "".join(k for k, n in zip("ABCD", w["guides"], strict=True) if n in moved)


def geometry() -> Record:
    base = {
        "shift": 7,
        "rail": [0, 19],
        "cutouts": [-13, 1, 5, 10],
        "guides": [8, 12, 14, 17],
    }
    worlds = {
        "base": base,
        "twin": base | {"shift": 12},
        "other_phase": base | {"shift": 3},
        "long_rail": base | {"shift": 27, "rail": [20, 39]},
        "other_cutouts": base | {"cutouts": [-13, 1, 2, 10]},
        "other_guides": base | {"guides": [8, 12, 13, 15]},
    }
    return {"worlds": worlds, "core": list(CORE), "controls": CONTROLS}


def view(number: int) -> View:
    return View(
        number,
        ROLES[number] if number < 10 else f"Alternate physical fixture {number}",
        (1, 0, 12),
        (1, 0, 0),
        55,
        f"{number:02}",
    )
