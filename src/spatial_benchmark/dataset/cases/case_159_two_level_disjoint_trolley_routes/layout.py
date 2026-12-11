"""Two opposed, keyed routes with a fitted mechanical release timing."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import layout

from .plates import observations

CASE_ID = "two_level_disjoint_trolley_routes"
TITLE = "Opposed trolleys sharing a narrow mezzanine passage"
QUERY = CASE_ID
QUESTION = (
    "Which pairs can run without touching an overhead bar, meeting in the narrow passage, "
    "or bringing the lower trolley up to its transfer lip? Select all that apply."
)
OPTIONS = {letter: f"Pair {letter}" for letter in "ABCD"}
FIELDS = (
    *(letter + side for letter in "ABCD" for side in ("north", "south")),
    "mount",
    *(f"head{i}" for i in range(4)),
    "trucknorth",
    "trucksouth",
    "rise",
    *(letter + end for letter in "ABCD" for end in ("lower", "landing")),
    *(letter + end for letter in "ABCD" for end in ("upper_run", "lower_run")),
    "lane_span",
    "truck_span",
    "lower_release",
)

BASE = dict(
    zip(
        FIELDS,
        (
            0,
            2,
            1,
            2,
            2,
            0,
            3,
            0,
            2,
            8,
            2,
            9,
            8,
            4,
            5,
            2,
            2,
            7,
            2,
            8,
            2,
            8,
            6,
            6,
            2,
            1,
            5,
            3,
            8,
            1,
            6,
            4,
            2,
            1,
            6,
        ),
        strict=True,
    )
)
TWIN = BASE | {"lower_release": 0}
CONTROLS = {
    "omit_upper_ports": (BASE | {"Anorth": 1}, ""),
    "omit_lower_mount": (BASE | {"mount": 3}, "C"),
    "omit_overhead_bars": (BASE | {"head0": 3}, ""),
    "omit_transfer_lips": (BASE | {"Alanding": 3}, ""),
    "omit_approach_geometry": (BASE | {"Aupper_run": 9}, ""),
    "omit_fitted_release": (TWIN, "C"),
}


def checks(state: dict[str, int], letter: str) -> tuple[bool, ...]:
    upper = state[letter + "north"]
    lower = (state["mount"] - state[letter + "south"]) % 4
    upper_enter = state[letter + "upper_run"]
    lower_enter = state[letter + "lower_run"] + state["lower_release"]
    crossing_length = state["lane_span"] + state["truck_span"]
    clear_timing = (
        upper_enter + crossing_length < lower_enter
        or lower_enter + crossing_length < upper_enter
    )
    return (
        upper != lower or clear_timing,
        state["trucknorth"] < state[f"head{upper}"]
        and state["trucksouth"] < state[f"head{lower}"],
        state[letter + "lower"] + state["rise"] < state[letter + "landing"],
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if all(checks(state, letter)))


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
