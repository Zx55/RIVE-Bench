"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    bay_pair,
    foil,
    register,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Plate,
    Point2,
    layout,
)

State = dict[str, int]
CASE_ID = "ratchet_slack_second_reach"
QUERY = CASE_ID
TITLE = "Backlash and first reach of a lug"
QUESTION = (
    "In which keyed cam trials does the carriage first reach the trial's lug "
    "during the final forward stroke and before hitting the hard stop? "
    "The pawl holds the carriage during the backstroke. Select all that apply."
)
OPTIONS = {"A": "Lug A", "B": "Lug B", "C": "Lug C", "D": "Lug D"}
FIELDS = (
    "take",
    "back",
    "aA",
    "bA",
    "aB",
    "bB",
    "aC",
    "bC",
    "aD",
    "bD",
    "stop",
    "lugA",
    "lugB",
    "lugC",
    "lugD",
)
BASE = {
    "take": 3,
    "stop": 12,
    "back": 2,
    "aA": 11,
    "aB": 7,
    "aC": 12,
    "aD": 5,
    "bA": 14,
    "bB": 13,
    "bC": 9,
    "bD": 1,
    "lugA": 11,
    "lugB": 13,
    "lugC": 10,
    "lugD": 3,
}
TWIN = BASE | {"take": 1}
CONTROLS = {
    "omit_view_1": (BASE | {"take": 1}, "A"),
    "omit_view_2": (BASE | {"aA": 15}, "C"),
    "omit_view_3": (BASE | {"stop": 14}, "ABC"),
}

LIMITS = {
    "take": (-2, 6),
    "back": (-2, 6),
    "aA": (-2, 16),
    "bA": (-2, 16),
    "aB": (-2, 9),
    "bB": (-2, 15),
    "aC": (-2, 14),
    "bC": (-2, 11),
    "aD": (-2, 7),
    "bD": (-2, 18),
    "stop": (-2, 14),
    "lugA": (-2, 13),
    "lugB": (-2, 15),
    "lugC": (-2, 12),
    "lugD": (-2, 6),
}


def ratchet(s: State, c: str) -> bool:
    first, second, lug = s["a" + c], s["b" + c], s["lug" + c]
    full_slack = s["take"]
    held = max(0, first - full_slack)
    slack = min(s["back"], full_slack)
    uncapped_end = held + max(0, second - slack)
    return held < lug <= uncapped_end and lug < s["stop"]


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if ratchet(state, c))


def observed_slack(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (0, state["take"]),
        label="FREE CONTACT FACE AND ENGAGED FACE",
        direction_label="THE BACKSTOP PAWL KEEPS THE CARRIAGE HELD",
        window=True,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["lugA"], state["stop"]),
        label="A / LUG AND CARRIAGE STOP",
        direction_label="A FIXED TO GUIDE, NOT DRIVE CAM",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Pawl and seated backlash spacer",
            (RegisterReading("take", "FULL SLACK TRAVEL", "jaw"),),
            state,
            LIMITS,
            note="PAWL HOLDS CARRIAGE DURING BACKSTROKE / START ON FREE FLANK",
            illustration=observed_slack,
            theme=0,
        ),
        register(
            "Keyed cam stroke sample",
            (
                RegisterReading("back", "COMMON BACKSTROKE", "sled"),
                RegisterReading("aA", "A FIRST FORWARD", "stop"),
                RegisterReading("bA", "A FINAL FORWARD", "stop"),
                RegisterReading("aB", "B FIRST FORWARD", "stop"),
                RegisterReading("bB", "B FINAL FORWARD", "stop"),
                RegisterReading("aC", "C FIRST FORWARD", "stop"),
                RegisterReading("bC", "C FINAL FORWARD", "stop"),
                RegisterReading("aD", "D FIRST FORWARD", "stop"),
                RegisterReading("bD", "D FINAL FORWARD", "stop"),
            ),
            state,
            LIMITS,
            note="ALL STROKES SHARE THE SAME TICK LENGTH",
            theme=1,
        ),
        register(
            "Carriage stops and keyed test lugs",
            (
                RegisterReading("stop", "CARRIAGE HARD STOP", "stop"),
                RegisterReading("lugA", "A LUG FROM START", "collar"),
                RegisterReading("lugB", "B LUG FROM START", "collar"),
                RegisterReading("lugC", "C LUG FROM START", "collar"),
                RegisterReading("lugD", "D LUG FROM START", "collar"),
            ),
            state,
            LIMITS,
            note="LUG STATIONS AND STOP SHARE CARRIAGE START ZERO",
            theme=2,
            illustration=observed_bay_2,
        ),
        foil(
            "Pawl-free spare ring",
            identity="STORAGE CARRIER / FORK SOCKET",
            shape="fork",
            span=7.9,
            offsets=(-1.6, 2.6, 3.05),
            theme=1,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
