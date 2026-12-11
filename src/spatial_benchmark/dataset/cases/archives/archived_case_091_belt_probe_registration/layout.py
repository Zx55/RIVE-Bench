"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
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
CASE_ID = "belt_probe_registration"
QUERY = CASE_ID
TITLE = "Installed belt travel and probe collar"
QUESTION = "Starting with the probe at its marked detent, pull the input belt to its stop detent. The detents and collar centers are indexed on the marked ticks. Which collar center will the tip reach? Choose one."
OPTIONS = {"A": "Collar A", "B": "Collar B", "C": "Collar C", "D": "Collar D"}
FIELDS = ("ratio", "start", "draw", "pA", "pB", "pC", "pD")
BASE = {"start": 4, "draw": 4, "ratio": 2, "pA": 8, "pB": 16, "pC": 12, "pD": 20}
TWIN = BASE | {"ratio": 1}
CONTROLS = {
    "omit_view_1": (BASE | {"ratio": 1}, "A"),
    "omit_view_2": (BASE | {"draw": 2}, "A"),
}

LIMITS = {
    "ratio": (-2, 6),
    "start": (-2, 6),
    "draw": (-2, 6),
    "pA": (-2, 10),
    "pB": (-2, 18),
    "pC": (-2, 14),
    "pD": (-2, 22),
}


def probe(s: State, c: str) -> bool:
    return s["start"] + s["draw"] * s["ratio"] == s["p" + c]


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if probe(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    drive_sample(plate, state, anchor, (("ratio", "PROBE SAMPLE"),))


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Coupled input and probe sample",
            (RegisterReading("ratio", "PROBE TRAVEL PER INPUT UNIT", "gear"),),
            state,
            LIMITS,
            note="SQUARE-KEY DRIVE SAMPLE / ONE INPUT UNIT",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Belt stop and probe guide",
            (
                RegisterReading("start", "PROBE START", "sled"),
                RegisterReading("draw", "INPUT STROKE", "stop"),
                RegisterReading("pA", "A COLLAR", "collar"),
                RegisterReading("pB", "B COLLAR", "collar"),
                RegisterReading("pC", "C COLLAR", "collar"),
                RegisterReading("pD", "D COLLAR", "collar"),
            ),
            state,
            LIMITS,
            note="INDEXED STOPS AND COLLARS / COMMON DATUM",
            theme=1,
        ),
        foil(
            "Detached pulley and round arbor",
            identity="LOOSE PULLEY / ROUND ARBOR",
            shape="circle",
            span=5.8,
            offsets=(-1.27, 1.31),
            theme=2,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
