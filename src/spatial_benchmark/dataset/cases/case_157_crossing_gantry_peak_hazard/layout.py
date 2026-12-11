"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    bay_pair,
    foil,
    register,
    track_section,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Plate,
    Point2,
    layout,
)

State = dict[str, int]
CASE_ID = "crossing_gantry_peak_hazard"
QUERY = CASE_ID
TITLE = "Coupled crossing-gantry sweep clearance"
QUESTION = "Which setups let the loaded gantry run without its load touching the crossing blade? Test contact only while both carriers occupy the marked crossing, and use the blade underside as the contact limit. Select all that apply."
OPTIONS = {"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"}
FIELDS = (
    "start",
    "peak",
    "end",
    "roof",
    "turn",
    "stop",
    "aA",
    "bA",
    "aB",
    "bB",
    "aC",
    "bC",
    "aD",
    "bD",
    "pA",
    "qA",
    "pB",
    "qB",
    "pC",
    "qC",
    "pD",
    "qD",
)
BASE = {
    "start": 3,
    "peak": 11,
    "end": 4,
    "turn": 8,
    "stop": 16,
    "roof": 9,
    "aA": 7,
    "bA": 11,
    "pA": 7,
    "qA": 12,
    "aB": 1,
    "bB": 5,
    "pB": 3,
    "qB": 11,
    "aC": 7,
    "bC": 13,
    "pC": 11,
    "qC": 14,
    "aD": 2,
    "bD": 14,
    "pD": 3,
    "qD": 13,
}
TWIN = BASE | {"start": 7}
CONTROLS = {
    "omit_view_1": (BASE | {"start": 7}, "C"),
    "omit_view_2": (BASE | {"turn": 5}, "C"),
    "omit_view_3": (BASE | {"bB": 7}, "C"),
    "omit_view_4": (BASE | {"pC": 8}, "B"),
}

LIMITS = {
    "start": (-2, 9),
    "peak": (-2, 13),
    "end": (-2, 6),
    "roof": (-2, 11),
    "turn": (-2, 10),
    "stop": (-2, 18),
    "aA": (-2, 9),
    "bA": (-2, 13),
    "aB": (-2, 6),
    "bB": (-2, 9),
    "aC": (-2, 9),
    "bC": (-2, 15),
    "aD": (-2, 6),
    "bD": (-2, 16),
    "pA": (-2, 9),
    "qA": (-2, 14),
    "pB": (-2, 6),
    "qB": (-2, 13),
    "pC": (-2, 13),
    "qC": (-2, 16),
    "pD": (-2, 6),
    "qD": (-2, 15),
}


def envelope(s: State, c: str) -> bool:
    a, b, p, q = (s[key + c] for key in ("a", "b", "p", "q"))
    h0, hp, h1, turn, stop = (
        s[key] for key in ("start", "peak", "end", "turn", "stop")
    )
    if not 0 < a < b < stop or not 0 < p < q < stop:
        return False
    begin, end = max(a, p), min(b, q)
    if begin > end:
        return True

    def height(t: int) -> int:
        if t <= turn:
            return (h0 * turn + (hp - h0) * t) * (stop - turn)
        return (hp * (stop - turn) + (h1 - hp) * (t - turn)) * turn

    # Endpoints and the one possible internal peak are a complete critical set.
    critical = [begin, end]
    if begin < turn < end:
        critical.append(turn)
    return max(map(height, critical)) < s["roof"] * turn * (stop - turn)


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if envelope(state, c))


def observed_section(plate: Plate, state: State, anchor: Point2) -> None:
    track_section(
        plate,
        anchor,
        (
            (0, state["start"]),
            (1, state["peak"]),
            (2, state["end"]),
        ),
        label="CAM PROFILE BY KNOT / CLOCK IN SEPARATE VIEW",
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["aA"], state["bA"]),
        label="A / GANTRY CROSSING WINDOW",
        direction_label="COMMON CAM TIME",
        window=True,
    )


def observed_bay_3(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["pA"], state["qA"]),
        label="A / BLADE CROSSING WINDOW",
        direction_label="COMMON CAM TIME",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Gantry lift profile and fitted blade",
            (
                RegisterReading("start", "LIFT START HEIGHT", "wall"),
                RegisterReading("peak", "MIDSTROKE PEAK HEIGHT", "wall"),
                RegisterReading("end", "LIFT END HEIGHT", "wall"),
                RegisterReading("roof", "BLADE UNDERSIDE", "wall"),
            ),
            state,
            LIMITS,
            note="STRAIGHT CAM FLANKS / HEIGHT DEFINED BY THREE KNOTS",
            theme=0,
            illustration=observed_section,
        ),
        register(
            "Shared drive timing at turnaround",
            (
                RegisterReading("turn", "PEAK CAM TIME", "stop"),
                RegisterReading("stop", "DRIVE END TIME", "stop"),
            ),
            state,
            LIMITS,
            note="COMMON CLOCK FOR THE CAM PEAK AND CUTOFF",
            theme=1,
        ),
        register(
            "Loaded gantry approach rails",
            (
                RegisterReading("aA", "A GANTRY ENTERS CROSSING", "sled"),
                RegisterReading("bA", "A GANTRY LEAVES CROSSING", "sled"),
                RegisterReading("aB", "B GANTRY ENTERS CROSSING", "sled"),
                RegisterReading("bB", "B GANTRY LEAVES CROSSING", "sled"),
                RegisterReading("aC", "C GANTRY ENTERS CROSSING", "sled"),
                RegisterReading("bC", "C GANTRY LEAVES CROSSING", "sled"),
                RegisterReading("aD", "D GANTRY ENTERS CROSSING", "sled"),
                RegisterReading("bD", "D GANTRY LEAVES CROSSING", "sled"),
            ),
            state,
            LIMITS,
            note="CLOCK IS THE SAME AS THE LIFT CAM START",
            theme=2,
            illustration=observed_bay_2,
        ),
        register(
            "Crossing-blade carriage rails",
            (
                RegisterReading("pA", "A BLADE ENTERS CROSSING", "sled"),
                RegisterReading("qA", "A BLADE LEAVES CROSSING", "sled"),
                RegisterReading("pB", "B BLADE ENTERS CROSSING", "sled"),
                RegisterReading("qB", "B BLADE LEAVES CROSSING", "sled"),
                RegisterReading("pC", "C BLADE ENTERS CROSSING", "sled"),
                RegisterReading("qC", "C BLADE LEAVES CROSSING", "sled"),
                RegisterReading("pD", "D BLADE ENTERS CROSSING", "sled"),
                RegisterReading("qD", "D BLADE LEAVES CROSSING", "sled"),
            ),
            state,
            LIMITS,
            note="CLOCK IS THE SAME AS THE LIFT CAM START",
            theme=3,
            illustration=observed_bay_3,
        ),
        foil(
            "Inspection blade on stand",
            identity="PARKED BLADE / LONG SLOT",
            shape="slot",
            span=9.3,
            offsets=(-2.94, -2.23, 3.09),
            theme=2,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
