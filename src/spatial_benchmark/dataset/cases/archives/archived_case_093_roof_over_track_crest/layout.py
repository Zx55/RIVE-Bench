"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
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
CASE_ID = "roof_over_track_crest"
QUERY = CASE_ID
TITLE = "Track crest under a service roof"
QUESTION = "In which setup does the carrier's top point clear the roof throughout the pass? Check the point directly above the track position, at the marked offset above the track. Choose one."
OPTIONS = {"A": "Carrier A", "B": "Carrier B", "C": "Carrier C", "D": "Carrier D"}
FIELDS = (
    "peak",
    "height",
    "loA",
    "hiA",
    "riseA",
    "loB",
    "hiB",
    "riseB",
    "loC",
    "hiC",
    "riseC",
    "loD",
    "hiD",
    "riseD",
    "roof",
)
BASE = {
    "peak": 8,
    "height": 9,
    "roof": 13,
    "loA": 1,
    "hiA": 8,
    "riseA": 5,
    "loB": 10,
    "hiB": 14,
    "riseB": 5,
    "loC": 3,
    "hiC": 13,
    "riseC": 7,
    "loD": 7,
    "hiD": 10,
    "riseD": 9,
}
TWIN = BASE | {"peak": 10}
CONTROLS = {
    "omit_view_1": (BASE | {"peak": 10}, "A"),
    "omit_view_2": (BASE | {"hiA": 5, "loB": 7}, "A"),
}

LIMITS = {
    "peak": (-2, 12),
    "height": (-2, 11),
    "loA": (-2, 6),
    "hiA": (-2, 10),
    "riseA": (-2, 7),
    "loB": (-2, 12),
    "hiB": (-2, 16),
    "riseB": (-2, 7),
    "loC": (-2, 6),
    "hiC": (-2, 15),
    "riseC": (-2, 9),
    "loD": (-2, 9),
    "hiD": (-2, 12),
    "riseD": (-2, 11),
    "roof": (-2, 15),
}


def crest(s: State, c: str) -> bool:
    left, right = s["lo" + c], s["hi" + c]
    peak = s["peak"]
    separation = max(0, left - peak, peak - right)
    maximum = s["height"] + s["rise" + c] - separation
    return left < right and maximum < s["roof"]


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if crest(state, c))


def observed_section(plate: Plate, state: State, anchor: Point2) -> None:
    track_section(
        plate,
        anchor,
        (
            (1, state["height"] - state["peak"] + 1),
            (state["peak"], state["height"]),
            (15, state["height"] - 15 + state["peak"]),
        ),
        label="STRAIGHT TRACK FLANKS / LEVEL CARRIER",
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Track section with seated crest spacer",
            (
                RegisterReading("peak", "CREST STATION", "stop"),
                RegisterReading("height", "CREST HEIGHT", "wall"),
            ),
            state,
            LIMITS,
            note="STRAIGHT FLANKS / ONE HEIGHT UNIT PER TRACK UNIT",
            theme=0,
            illustration=observed_section,
        ),
        register(
            "Roof spans and carrier bodies",
            (
                RegisterReading("loA", "A ROOF ENTRY", "jaw"),
                RegisterReading("hiA", "A ROOF EXIT", "jaw"),
                RegisterReading("riseA", "A TOP ABOVE TRACK", "wall"),
                RegisterReading("loB", "B ROOF ENTRY", "jaw"),
                RegisterReading("hiB", "B ROOF EXIT", "jaw"),
                RegisterReading("riseB", "B TOP ABOVE TRACK", "wall"),
                RegisterReading("loC", "C ROOF ENTRY", "jaw"),
                RegisterReading("hiC", "C ROOF EXIT", "jaw"),
                RegisterReading("riseC", "C TOP ABOVE TRACK", "wall"),
                RegisterReading("loD", "D ROOF ENTRY", "jaw"),
                RegisterReading("hiD", "D ROOF EXIT", "jaw"),
                RegisterReading("riseD", "D TOP ABOVE TRACK", "wall"),
                RegisterReading("roof", "UNDERSIDE HEIGHT", "wall"),
            ),
            state,
            LIMITS,
            note="COMMON TRACK DATUM / RIGID LEVEL CARRIER",
            theme=1,
        ),
        foil(
            "Roof panel on detached supports",
            identity="PARKING RACK / DIAMOND PIN",
            shape="diamond",
            span=8.4,
            offsets=(-2.5, 2.81),
            theme=1,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
