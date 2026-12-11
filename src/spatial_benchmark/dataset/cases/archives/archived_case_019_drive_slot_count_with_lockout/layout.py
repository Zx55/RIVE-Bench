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
CASE_ID = "drive_slot_count_with_lockout"
QUERY = CASE_ID
TITLE = "Repeated drum strikes with a synchronized lockout"
QUESTION = "Which drums give exactly two usable strikes before the drive stops? A strike is usable only in its tray's collection window (including both ends) and while the other drum is more than one marked pitch away from its lockout index. Select all that apply."
OPTIONS = {"A": "Drum A", "B": "Drum B", "C": "Drum C", "D": "Drum D"}
FIELDS = (
    "v",
    "w",
    "stop",
    "pitch",
    "rA",
    "bA",
    "rB",
    "bB",
    "rC",
    "bC",
    "rD",
    "bD",
    "aA",
    "zA",
    "aB",
    "zB",
    "aC",
    "zC",
    "aD",
    "zD",
)
BASE = {
    "v": 2,
    "w": 3,
    "stop": 19,
    "pitch": 9,
    "rA": 2,
    "rB": 5,
    "rC": 1,
    "rD": 8,
    "bA": 5,
    "bB": 2,
    "bC": 3,
    "bD": 2,
    "aA": 4,
    "aB": 4,
    "aC": 4,
    "aD": 1,
    "zA": 12,
    "zB": 15,
    "zC": 17,
    "zD": 28,
}
TWIN = BASE | {"v": 1}
CONTROLS = {
    "omit_view_1": (BASE | {"v": 1}, "BD"),
    "omit_view_2": (BASE | {"rA": 4}, "D"),
    "omit_view_3": (BASE | {"aC": 6}, "ACD"),
    "cutoff_absent": (BASE | {"stop": 30}, "A"),
}

LIMITS = {
    "v": (-2, 6),
    "w": (-2, 6),
    "stop": (-2, 27),
    "pitch": (-2, 11),
    "rA": (-2, 6),
    "bA": (-2, 7),
    "rB": (-2, 7),
    "bB": (-2, 6),
    "rC": (-2, 6),
    "bC": (-2, 6),
    "rD": (-2, 10),
    "bD": (-2, 6),
    "aA": (-2, 6),
    "zA": (-2, 14),
    "aB": (-2, 7),
    "zB": (-2, 16),
    "aC": (-2, 7),
    "zC": (-2, 19),
    "aD": (-2, 6),
    "zD": (-2, 30),
}


def drum(s: State, c: str) -> bool:
    first_strike, lockout, open_tick, close_tick = (
        s[key + c] for key in ("r", "b", "a", "z")
    )
    v, w, stop, period = (s[key] for key in ("v", "w", "stop", "pitch"))
    if open_tick >= close_tick or not (
        1 <= first_strike < period and 1 <= lockout < period
    ):
        return False
    accepted = 0
    for strike in range(first_strike, v * stop, period):
        if not open_tick * v <= strike <= close_tick * v:
            continue
        phase_offset = (strike * w - lockout * v) % (period * v)
        error = min(phase_offset, period * v - phase_offset)
        accepted += error > v
    return accepted == 2


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if drum(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    drive_sample(
        plate,
        state,
        anchor,
        (("v", "STRIKER ADVANCE"), ("w", "COMPANION LOCKOUT ADVANCE")),
        teeth=state["pitch"],
    )


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["rA"], state["bA"]),
        label="A / STRIKER AND COMPANION DISTANCES",
        direction_label="SEPARATE INDEX RINGS · POSITIVE SENSE",
        window=True,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["aA"], state["zA"]),
        label="A / COLLECTION CONTACTS",
        direction_label="OPEN AND CLOSE IN SHARED TICK DATUM",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Keyed timing shaft and terminal stop",
            (
                RegisterReading("v", "STRIKER PITCHES PER TICK", "gear"),
                RegisterReading("w", "LOCKOUT PITCHES PER TICK", "gear"),
                RegisterReading("stop", "DRIVE STOP TICK", "stop"),
                RegisterReading("pitch", "PITCHES PER REVOLUTION", "gear"),
            ),
            state,
            LIMITS,
            note="BOTH WHEELS ADVANCE IN THE POSITIVE INDICATED SENSE",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Clockwork striker and lockout registers",
            (
                RegisterReading("rA", "A STRIKER FIRST INDEX DISTANCE", "collar"),
                RegisterReading("bA", "A LOCKOUT INDEX DISTANCE", "collar"),
                RegisterReading("rB", "B STRIKER FIRST INDEX DISTANCE", "collar"),
                RegisterReading("bB", "B LOCKOUT INDEX DISTANCE", "collar"),
                RegisterReading("rC", "C STRIKER FIRST INDEX DISTANCE", "collar"),
                RegisterReading("bC", "C LOCKOUT INDEX DISTANCE", "collar"),
                RegisterReading("rD", "D STRIKER FIRST INDEX DISTANCE", "collar"),
                RegisterReading("bD", "D LOCKOUT INDEX DISTANCE", "collar"),
            ),
            state,
            LIMITS,
            note="FORWARD DISTANCES TO THE FIRST STRIKE AND COMPANION INDEX",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Tray collection arms on the common drive clock",
            (
                RegisterReading("aA", "A COLLECTION OPENS", "stop"),
                RegisterReading("zA", "A COLLECTION CLOSES", "stop"),
                RegisterReading("aB", "B COLLECTION OPENS", "stop"),
                RegisterReading("zB", "B COLLECTION CLOSES", "stop"),
                RegisterReading("aC", "C COLLECTION OPENS", "stop"),
                RegisterReading("zC", "C COLLECTION CLOSES", "stop"),
                RegisterReading("aD", "D COLLECTION OPENS", "stop"),
                RegisterReading("zD", "D COLLECTION CLOSES", "stop"),
            ),
            state,
            LIMITS,
            note="COLLECTION CLOCK USES COMMON START ZERO",
            theme=2,
            illustration=observed_bay_2,
        ),
        foil(
            "Loose eight-pin spare",
            identity="UNKEYED INDEXING SPARE",
            shape="circle",
            span=5.2,
            offsets=(-1.41, 1.19, 1.72, 1.97),
            theme=1,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
