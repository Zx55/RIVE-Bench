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
CASE_ID = "return_scan_double_exposure"
QUERY = CASE_ID
TITLE = "Returning inspection trolley exposure windows"
QUESTION = "Which stations can photograph the trolley on both the outward pass and the return before shutdown? Any positive time inside the marked bay while its camera is enabled counts as an exposure. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}
FIELDS = (
    "turn",
    "speed",
    "pA",
    "qA",
    "pB",
    "qB",
    "pC",
    "qC",
    "pD",
    "qD",
    "gA",
    "hA",
    "gB",
    "hB",
    "gC",
    "hC",
    "gD",
    "hD",
    "stop",
)
BASE = {
    "turn": 12,
    "speed": 2,
    "stop": 25,
    "pA": 7,
    "pB": 1,
    "pC": 4,
    "pD": 7,
    "qA": 10,
    "qB": 4,
    "qC": 7,
    "qD": 9,
    "gA": 13,
    "gB": 3,
    "gC": 0,
    "gD": 3,
    "hA": 17,
    "hB": 31,
    "hC": 27,
    "hD": 17,
}
TWIN = BASE | {"gA": 1}
CONTROLS = {
    "earlier_reversal": (BASE | {"turn": 11}, "CD"),
    "longer_d_bay": (BASE | {"qD": 10}, "CD"),
    "earlier_a_camera_contact": (TWIN, "AC"),
    "later_shutdown": (BASE | {"stop": 32}, "BC"),
}

LIMITS = {
    "turn": (-2, 14),
    "speed": (-2, 6),
    "pA": (-2, 9),
    "qA": (-2, 12),
    "pB": (-2, 6),
    "qB": (-2, 6),
    "pC": (-2, 6),
    "qC": (-2, 9),
    "pD": (-2, 9),
    "qD": (-2, 11),
    "gA": (-2, 15),
    "hA": (-2, 19),
    "gB": (-2, 6),
    "hB": (-2, 33),
    "gC": (-2, 6),
    "hC": (-2, 29),
    "gD": (-2, 6),
    "hD": (-2, 20),
    "stop": (-2, 34),
}


def twice(s: State, c: str) -> bool:
    start, end, enable, disable = (s[key + c] for key in ("p", "q", "g", "h"))
    turn, return_duration, cutoff = (s[key] for key in ("turn", "speed", "stop"))
    return_enter = turn + (turn - end) * return_duration
    return_exit = turn + (turn - start) * return_duration
    return (
        start < end < turn
        and max(enable, start) < min(disable, end)
        and max(enable, return_enter) < min(disable, return_exit, cutoff)
    )


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if twice(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    drive_sample(
        plate, state, anchor, (("speed", "REVERSED DRIVE"),), reverse=("speed",)
    )


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["pA"], state["qA"]),
        label="A / FINITE CAMERA BAY",
        direction_label="TRACK FORWARD INCREASES TO THE RIGHT",
        window=True,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["gA"], state["hA"]),
        label="A / ENABLE CAM",
        direction_label="CAM START AND END FACES",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Installed trolley drum and reverse block",
            (
                RegisterReading("turn", "TURN AT STATION", "stop"),
                RegisterReading("speed", "RETURN TIME PER TRACK UNIT", "gear"),
            ),
            state,
            LIMITS,
            note="OUTWARD: ONE UNIT PER TICK / REVERSE WITHOUT PAUSE",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Four camera bays along one guide",
            (
                RegisterReading("pA", "A BAY ENTRY", "jaw"),
                RegisterReading("qA", "A BAY EXIT", "jaw"),
                RegisterReading("pB", "B BAY ENTRY", "jaw"),
                RegisterReading("qB", "B BAY EXIT", "jaw"),
                RegisterReading("pC", "C BAY ENTRY", "jaw"),
                RegisterReading("qC", "C BAY EXIT", "jaw"),
                RegisterReading("pD", "D BAY ENTRY", "jaw"),
                RegisterReading("qD", "D BAY EXIT", "jaw"),
            ),
            state,
            LIMITS,
            note="BAY EDGES USE THE TROLLEY START AS ZERO",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Camera enable cams",
            (
                RegisterReading("gA", "A ENABLE", "stop"),
                RegisterReading("hA", "A DISABLE", "stop"),
                RegisterReading("gB", "B ENABLE", "stop"),
                RegisterReading("hB", "B DISABLE", "stop"),
                RegisterReading("gC", "C ENABLE", "stop"),
                RegisterReading("hC", "C DISABLE", "stop"),
                RegisterReading("gD", "D ENABLE", "stop"),
                RegisterReading("hD", "D DISABLE", "stop"),
            ),
            state,
            LIMITS,
            note="ENABLE AND DISABLE TICKS USE THE SAME DRIVE START",
            theme=2,
            illustration=observed_bay_2,
        ),
        register(
            "Master power cutoff",
            (RegisterReading("stop", "SHUTDOWN TIME", "stop"),),
            state,
            LIMITS,
            note="DRIVE CLOCK ZERO IS TROLLEY START",
            theme=3,
        ),
        foil(
            "Inspection hood removed from trolley",
            identity="UNPLUGGED CARRIAGE HEAD",
            shape="fork",
            span=6.3,
            offsets=(-1.8, 0.1, 1.58),
            theme=2,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
