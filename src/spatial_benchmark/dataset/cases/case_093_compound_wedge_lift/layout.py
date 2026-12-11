"""Indexed onset positions, affine spans and alternative rigid safety stops."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "compound_wedge_lift"
TITLE = "Two-stage wedge and overhanging stops"
QUERY = "finger_touches_which_stops_over_full_wedge_slide"
QUESTION = (
    "Push the brass slide from its first stop to its last. Its finger rises by the sum of the rises "
    "from the two fitted wedges. Which shoulder stops would the finger tip touch? Install each "
    "stop separately. Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Stop {letter}" for letter in "ABCD"}
NAMES = (
    "First wedge behind guard",
    "Second wedge behind guide",
    "Fitted followers and full stroke",
    "Removable shoulder stop geometry",
    "Incompatible service wedge",
)
CONTROL_ROLES = {
    11: (1, "twin"),
    12: (2, "omit_second"),
    13: (3, "omit_onsets"),
    14: (4, "omit_shoulders"),
}
SOURCE = (1, 2, 3, 4)
GRID_MM = 100


def top_twice(t: int, state: Record) -> int:
    return 2 * state["initial"] + sum(
        m * max(0, t - a) for m, a in zip(state["slopes"], state["onsets"], strict=True)
    )


def state(name: str) -> Record:
    stops = [[80, 150, 240], [200, 300, 165], [370, 450, 400], [480, 550, 380]]
    if name == "omit_shoulders":
        stops[2][2] = 315
    model = {
        "slopes": [2 if name == "twin" else 1, 0 if name == "omit_second" else 1],
        "onsets": [0, 200] if name == "omit_onsets" else [100, 300],
        "initial": 100,
        "stroke": 600,
        "stops": stops,
    }
    answer = "".join(
        letter
        for letter, (lo, hi, z) in zip("ABCD", stops, strict=True)
        if lo <= min(hi, model["stroke"])
        and 2 * z <= top_twice(min(hi, model["stroke"]), model)
    )
    return model | {"answer": answer}


def geometry() -> Record:
    return {
        "states": {
            name: state(name)
            for name in ("base", "twin", "omit_second", "omit_onsets", "omit_shoulders")
        }
    }


def role_for(variant: str, number: int) -> tuple[int, str]:
    return CONTROL_ROLES.get(number, (number, variant))


def view(number: int) -> View:
    role, _ = role_for("base", number)
    return View(
        number,
        NAMES[role - 1] + (" control" if number in CONTROL_ROLES else ""),
        (0, 0, 13),
        (0, 0, 0),
        50,
    )
