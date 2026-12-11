"""Shared metric geometry, fixed cameras and answer-changing interventions."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

LAYOUT = read_json(Path(__file__).with_name("geometry.json"))
COLORS = tuple(LAYOUT["optionOrder"])
STATES = {
    "base": {
        "base": {},
        "omit_1": LAYOUT["controls"]["omit-1"],
        "omit_2": LAYOUT["controls"]["omit-2"],
    },
    "twin": {
        "base": LAYOUT["controls"]["same-bay-flip"],
        "omit_1": LAYOUT["controls"]["omit-1"],
        "omit_2": LAYOUT["controls"]["same-bay-flip"] | {"blue": 3030, "green": 3450},
    },
}
CAPTURES = {
    1: ("Survey face", "base", 1),
    2: ("Receiver face", "base", 2),
    3: ("Front omission / changed survey face", "omit_1", 1),
    4: ("Front omission / retained receiver face", "omit_1", 2),
    5: ("Rear omission / retained survey face", "omit_2", 1),
    6: ("Rear omission / changed receiver face", "omit_2", 2),
}
PIERS = tuple(LAYOUT["piers"]["centers"])
SIZE = (1280, 720)


def centers(variant: str, state: str) -> dict[str, int]:
    return {
        "gauge": LAYOUT["gauge"]["x"],
        **{name: data["x"] for name, data in LAYOUT["receivers"].items()},
    } | STATES[variant][state]


def answer(variant: str, state: str) -> str:
    data = centers(variant, state)
    distances = {name: abs(data["gauge"] - data[name]) for name in COLORS}
    winners = [
        name
        for name, distance in distances.items()
        if distance == min(distances.values())
    ]
    if len(winners) != 1:
        raise ValueError("The partition query requires a unique nearest plate.")
    return "ABCD"[COLORS.index(winners[0])]


def geometry() -> Record:
    return LAYOUT | {
        "states": {
            variant: {state: centers(variant, state) for state in pair}
            for variant, pair in STATES.items()
        },
    }


def camera(identifier: int) -> View:
    name, _, side = CAPTURES[identifier]
    shot = LAYOUT["views"][f"image-{side}"]
    return View(
        identifier,
        name,
        tuple(value / 1000 for value in shot["eye"]),
        tuple(value / 1000 for value in shot["look"]),
        36 * shot["focalPx"] / SIZE[0],
    )
