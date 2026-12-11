"""Metric scenery rack geometry shared by rendering and formal verification."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point

LETTERS = "ABCD"
FLATS = ("red", "ochre", "blue")
LAYOUT = read_json(Path(__file__).with_name("layout.json"))
PITCH = int(LAYOUT["track_pitch"])
CAPTURE_NAMES = {
    1: "Audience left overlap",
    2: "Audience right overlap",
    3: "Overhead apron",
    4: "Omit left overlap / retained right",
    5: "Omit left overlap / retained apron",
    6: "Omit right overlap / retained left",
    7: "Omit right overlap / retained apron",
    8: "Omit apron / retained left",
    9: "Omit apron / retained right",
}
CONTROLS = {4: (1, 2), 5: (1, 3), 6: (2, 1), 7: (2, 3), 8: (3, 1), 9: (3, 2)}
STATES = {
    "base": {
        "base": (0, 1, 2),
        "omit_1": (3, 1, 2),
        "omit_2": (0, 1, -1),
        "omit_3": (0, 1, 2),
    },
    "twin": {
        "base": (2, 1, 0),
        "omit_1": (-1, 1, 0),
        "omit_2": (2, 1, 3),
        "omit_3": (2, 1, 0),
    },
}


def geometry() -> Record:
    return LAYOUT | {
        "track_states": {
            variant: {state: list(slots) for state, slots in states.items()}
            for variant, states in STATES.items()
        },
        "strip_controls": {"base": ["B", "C"], "twin": ["C", "D"]},
    }


def camera(identifier: int) -> tuple[Point, Point, float, tuple[int, int]]:
    original = CONTROLS.get(identifier, (0, identifier))[1]
    config = LAYOUT["captures"][str(original)]
    x, y, z = (value / 1000 for value in config["eye"])
    target = (x, y, z - 1) if config["axis"] == "-z" else (x, y + 1, z)
    return (
        (x, y, z),
        target,
        36 * config["focal_px"] / max(config["size"]),
        tuple(config["size"]),
    )


def capture_state(variant: str, identifier: int) -> tuple[str, int, tuple[int, ...]]:
    omitted, original = CONTROLS.get(identifier, (0, identifier))
    state = f"omit_{omitted}" if omitted else "base"
    return state, original, STATES[variant][state]


def directions(variant: str, state: str) -> dict[str, tuple[int, int]]:
    result = {key: tuple(strip["direction"]) for key, strip in LAYOUT["strips"].items()}
    if state == "omit_3":
        p, q = geometry()["strip_controls"][variant]
        result[p], result[q] = result[q], result[p]
    return result


def answer(variant: str, state: str) -> str:
    red, _, blue = STATES[variant][state]
    outcomes = [
        mark
        for mark, (dx, dy) in directions(variant, state).items()
        if dx * (blue - red) == 2 * dy
    ]
    if len(outcomes) != 1:
        raise ValueError("Exactly one floor strip must be parallel to the socket line.")
    return outcomes[0]
