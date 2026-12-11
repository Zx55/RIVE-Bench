"""Shared metric layout and two-stop states for the workshop screen."""

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Self

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point

LAYOUT = read_json(Path(__file__).with_name("geometry.json"))
UNIT = LAYOUT["pitch_mm"] / 100_000
LETTERS = "ABCD"
OPTIONS = dict(zip(LETTERS, ("Blue", "Red", "Orange", "Green"), strict=True))
SOURCES = tuple(range(1, 6))
CONTROLS = {
    10 * omitted + original: (omitted, original)
    for omitted in SOURCES
    for original in SOURCES
}
ORACLE = 60


@dataclass(frozen=True)
class State:
    runs: int
    slide_start: int
    slide_stop: int
    plate_start: int
    bank_shift: int

    @property
    def plate_stop(self: Self) -> int:
        return self.plate_at(self.slide_stop)

    def plate_at(self: Self, slide: int) -> int:
        return self.plate_start + self.runs * (slide - self.slide_start)


def verified_state(control: int = 0) -> State:
    base = State(**LAYOUT["base"])
    if not control:
        return base
    entry = LAYOUT["controls"][control - 1]
    return replace(
        base, **{key: value for key, value in entry.items() if key != "withheld"}
    )


def keepers(variant: str, state: State) -> dict[str, int]:
    by_color = {
        entry["color"]: entry["z"] + state.bank_shift
        for entry in LAYOUT["bank"]["locations"]
    }
    if variant == "twin":
        by_color["Blue"], by_color["Red"] = by_color["Red"], by_color["Blue"]
    return {letter: by_color[color] for letter, color in OPTIONS.items()}


def verdict(variant: str, state: State) -> str:
    half = LAYOUT["plate"]["half_height"]
    radius = LAYOUT["bank"]["hole_radius"]
    found = [
        letter
        for letter, z in keepers(variant, state).items()
        if state.plate_stop - half <= z - radius
        and z + radius <= state.plate_stop + half
    ]
    if len(found) != 1:
        raise ValueError("The plate does not fully cover exactly one keeper.")
    return found[0]


def geometry() -> Record:
    return LAYOUT | {"twin_intervention": "exchange the blue and red keeper sleeves"}


def zmetric(z: float) -> float:
    return (z - LAYOUT["cage_datum"]["floor"]) * UNIT


def capture_id(identifier: int) -> tuple[int, int]:
    return CONTROLS.get(identifier, (0, identifier))


def camera(identifier: int) -> tuple[Point, Point, float, tuple[int, int]]:
    _, original = capture_id(identifier)
    if original == ORACLE:
        box = [-570, 1370, -410, 1820]
        size = (910, 1046)
    else:
        view = LAYOUT["views"][original - 1]
        box, size = view["box"], tuple(view["size"])
    left, right, low, high = box
    x, z = (left + right) / 2 * UNIT, zmetric((low + high) / 2)
    distance = 6.0
    return (
        (x, -distance, z),
        (x, 0.0, z),
        36 * distance / (max(right - left, high - low) * UNIT),
        size,
    )
