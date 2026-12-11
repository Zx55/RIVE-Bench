"""Six detents, keyed loads, and the fixed overhead sector."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import layout

from .plates import observations

CASE_ID = "six_slot_transfer_lock_and_lintel"
TITLE = "Six-position transfer drum under a fixed radial beam"
QUERY = CASE_ID
QUESTION = (
    "Which loads latch and reach the marked bay without touching anything above the track? "
    "Test each load separately. Select all that apply."
)
OPTIONS = {letter: f"Load {letter}" for letter in "ABCD"}

FIELDS = (
    *(letter + name for letter in "ABCD" for name in ("entry", "pitch", "cargo")),
    "face",
    "lock",
    "offset",
    "bay",
    "floor",
    *(letter + name for letter in "ABCD" for name in ("roof", "stack")),
    "beam_sector",
    "beam_roof",
)
BASE = {
    "Aentry": 1,
    "Apitch": 1,
    "Acargo": 3,
    "Bentry": 5,
    "Bpitch": 2,
    "Bcargo": 5,
    "Centry": 0,
    "Cpitch": 0,
    "Ccargo": 4,
    "Dentry": 1,
    "Dpitch": 1,
    "Dcargo": 2,
    "face": 5,
    "lock": 1,
    "offset": 2,
    "bay": 3,
    "floor": 2,
    "Aroof": 10,
    "Astack": 5,
    "Broof": 10,
    "Bstack": 5,
    "Croof": 9,
    "Cstack": 3,
    "Droof": 9,
    "Dstack": 3,
    "beam_sector": 1,
    "beam_roof": 4,
}
TWIN = BASE | {"beam_sector": 3}
CONTROLS = {
    "omit_mouth_and_stop": (BASE | {"Apitch": 2}, ""),
    "omit_opposed_key": (BASE | {"face": 4}, "D"),
    "omit_active_bay": (BASE | {"bay": 2}, "C"),
    "omit_destination_lintel": (BASE | {"Aroof": 4}, ""),
    "omit_fitted_sector": (TWIN, "B"),
    "omit_midcourse_clearance": (BASE | {"beam_roof": 10}, "AB"),
}


def checks(state: dict[str, int], letter: str) -> tuple[bool, ...]:
    start = (state[letter + "entry"] + state["offset"]) % 6
    load_key = (state["face"] - state[letter + "cargo"]) % 6
    travel = state[letter + "pitch"]
    terminal = (start + travel) % 6
    height = state[letter + "stack"] + state["floor"]

    # Between any two detents the footprint reaches the complete midway beam
    # only when this particular clockwise interval is traversed.
    crosses_beam = (state["beam_sector"] - start) % 6 < travel
    return (
        (start - load_key) % 6 == state["lock"],
        (terminal - state["bay"]) % 6 in (0, 1),
        height < state[letter + "roof"],
        not crosses_beam or height < state["beam_roof"],
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if all(checks(state, letter)))


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
