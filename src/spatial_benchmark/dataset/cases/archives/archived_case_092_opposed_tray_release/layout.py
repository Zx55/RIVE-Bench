"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    bay_pair,
    drive_sample,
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
CASE_ID = "opposed_tray_release"
QUERY = CASE_ID
TITLE = "Opposed tray handoff under a closing clamp"
QUESTION = "In which setups do the tray centers meet inside the clamp opening before it closes? Both trays move continuously at their indicated rates. Select all that apply."
OPTIONS = {"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"}
FIELDS = ("v", "w", "pA", "qA", "pB", "qB", "pC", "qC", "pD", "qD", "lo", "hi", "close")
BASE = {
    "v": 2,
    "w": 1,
    "lo": 6,
    "hi": 13,
    "close": 5,
    "pA": 10,
    "pB": 10,
    "pC": 5,
    "pD": 1,
    "qA": 23,
    "qB": 12,
    "qC": 13,
    "qD": 18,
}
TWIN = BASE | {"w": 2}
CONTROLS = {
    "omit_view_1": (BASE | {"w": 2}, "BCD"),
    "omit_view_2": (BASE | {"qB": 15}, "C"),
    "omit_view_3": (BASE | {"hi": 11}, "C"),
}

LIMITS = {
    "v": (-2, 6),
    "w": (-2, 6),
    "pA": (-2, 12),
    "qA": (-2, 25),
    "pB": (-2, 12),
    "qB": (-2, 17),
    "pC": (-2, 7),
    "qC": (-2, 15),
    "pD": (-2, 6),
    "qD": (-2, 20),
    "lo": (-2, 8),
    "hi": (-2, 15),
    "close": (-2, 7),
}


def clamp(s: State, c: str) -> bool:
    speed = s["v"] + s["w"]
    first, second = s["p" + c], s["q" + c]
    distance = second - first
    meeting_coordinate = s["w"] * first + s["v"] * second
    return (
        0 < distance < s["close"] * speed
        and s["lo"] * speed < meeting_coordinate < s["hi"] * speed
    )


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if clamp(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    drive_sample(
        plate,
        state,
        anchor,
        (("v", "RIGHTWARD FEED"), ("w", "LEFTWARD FEED")),
        reverse=("w",),
    )


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["pA"], state["qA"]),
        label="A / OPPOSING TRAYS",
        direction_label="GUIDE COORDINATE INCREASES RIGHTWARD",
        window=False,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["lo"], state["hi"]),
        label="CLAMP CLEAR OPENING",
        direction_label="VISIBLE FITTED JAWS",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Coupled opposing tray feeds",
            (
                RegisterReading("v", "RIGHTWARD TRAY RATE", "gear"),
                RegisterReading("w", "LEFTWARD TRAY RATE", "gear"),
            ),
            state,
            LIMITS,
            note="COMMON CLOCK / SIGNED FEED DIRECTIONS",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Two loaded tray guides",
            (
                RegisterReading("pA", "A RIGHTWARD START", "sled"),
                RegisterReading("qA", "A LEFTWARD START", "sled"),
                RegisterReading("pB", "B RIGHTWARD START", "sled"),
                RegisterReading("qB", "B LEFTWARD START", "sled"),
                RegisterReading("pC", "C RIGHTWARD START", "sled"),
                RegisterReading("qC", "C LEFTWARD START", "sled"),
                RegisterReading("pD", "D RIGHTWARD START", "sled"),
                RegisterReading("qD", "D LEFTWARD START", "sled"),
            ),
            state,
            LIMITS,
            note="ALL STARTS USE THE SAME GUIDE ZERO",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Clamp opening and cutoff",
            (
                RegisterReading("lo", "OPENING LEFT EDGE", "jaw"),
                RegisterReading("hi", "OPENING RIGHT EDGE", "jaw"),
                RegisterReading("close", "CLOSING TIME", "stop"),
            ),
            state,
            LIMITS,
            note="COMMON GUIDE ZERO / CLOSE TIME ON DRIVE CLOCK",
            theme=2,
            illustration=observed_bay_2,
        ),
        foil(
            "Padded spare jaw",
            identity="NO FEED CONNECTION / SLOT SHOE",
            shape="slot",
            span=7.2,
            offsets=(-2.13, -0.83, 1.9),
            theme=0,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
