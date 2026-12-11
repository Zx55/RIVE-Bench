"""Registered insert stops and the exact two-head travel model."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

from .plates import drive_pins, head_inserts, ring_calibration

CASE_ID = "opposed_headed_transfer_release"
TITLE = "Opposed transfer heads and two release bearings"
QUERY = CASE_ID
QUESTION = (
    "The heads share one ring at the same height. Each starts moving at its marked engagement time, "
    "turns clockwise at the common rate, and stays at its first stop. "
    "Which settings align both fins with their marks without the heads touching? Select all that apply."
)
OPTIONS = {letter: f"Setting {letter}" for letter in "ABCD"}

FIXED_PLATES = tuple(
    Plate(**data) for data in read_json(Path(__file__).with_name("geometry.json"))
)
GATES = tuple(f"{letter}_{head}_gate" for letter in "ABCD" for head in ("N", "S"))
FIELDS = (
    *(f"{letter}{field}" for letter in "ABCD" for field in ("north", "tooth")),
    *(f"{letter}{field}" for letter in "ABCD" for field in ("lever", "south")),
    "key",
    "side",
    "exit",
    "release",
    "north_start",
    "south_start",
    "pitch_ticks",
    "body_ticks",
    *GATES,
)
BASE = {
    "Anorth": 1,
    "Atooth": 2,
    "Asouth": 3,
    "Alever": 0,
    "Bnorth": 0,
    "Btooth": 3,
    "Bsouth": 0,
    "Blever": 3,
    "Cnorth": 0,
    "Ctooth": 3,
    "Csouth": 0,
    "Clever": 1,
    "Dnorth": 1,
    "Dtooth": 3,
    "Dsouth": 2,
    "Dlever": 3,
    "key": 1,
    "side": 2,
    "exit": 0,
    "release": 3,
    "north_start": 0,
    "south_start": 1,
    "pitch_ticks": 2,
    "body_ticks": 1,
    **dict.fromkeys(GATES, 0),
    "C_S_gate": 3,
}
TWIN = BASE | {"C_S_gate": 0}
CONTROLS = {
    "synchronous_c": (TWIN, "AC"),
    "advance_start": (BASE | {"south_start": 2}, "AC"),
    "different_north_fin": (BASE | {"Atooth": 0}, ""),
    "different_south_fin": (BASE | {"Alever": 1}, ""),
    "remount_south_key": (BASE | {"side": 0}, "B"),
    "turn_release_mark": (BASE | {"release": 1}, "B"),
}


def step(time: int, gate: int, travel: int) -> int:
    return min(max(0, time - gate), travel)


def gap_events(
    state: dict[str, int], setting: str, north_stop: int, south_stop: int
) -> tuple[int, ...]:
    north_start, south_start = state["north_start"], state["south_start"]
    pitch = state["pitch_ticks"]
    north_trip = (north_stop - north_start) % 4 * pitch
    south_trip = (south_stop - south_start) % 4 * pitch
    north_gate, south_gate = state[f"{setting}_N_gate"], state[f"{setting}_S_gate"]
    initial_gap = (south_start - north_start) % 4 * pitch
    event_ticks = (
        0,
        north_gate,
        south_gate,
        north_gate + north_trip,
        south_gate + south_trip,
    )

    return tuple(
        initial_gap + step(t, south_gate, south_trip) - step(t, north_gate, north_trip)
        for t in event_ticks
    )


def checks(state: dict[str, int], setting: str) -> tuple[bool, ...]:
    north = (state[f"{setting}north"] + state["key"]) % 4
    south = (state["side"] - state[f"{setting}south"]) % 4
    clearance = state["body_ticks"]
    period = 4 * state["pitch_ticks"]
    separated = all(
        clearance < gap < period - clearance
        for gap in gap_events(state, setting, north, south)
    )

    return (
        (north + state[f"{setting}tooth"]) % 4 == state["exit"],
        (south + state[f"{setting}lever"]) % 4 == state["release"],
        separated,
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if all(checks(state, letter)))


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda variant: [
            head_inserts(worlds[variant], "north"),
            head_inserts(worlds[variant], "south"),
            *FIXED_PLATES,
            ring_calibration(worlds[variant]),
            drive_pins(worlds[variant]),
        ],
        answer,
    )
