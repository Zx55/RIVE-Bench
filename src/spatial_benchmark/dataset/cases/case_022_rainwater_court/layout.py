"""Typed layout, continuous circuit centerlines, and physical option checks."""

from dataclasses import dataclass, replace
from math import pi
from typing import Self

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point, View

PALETTE = {
    "red": "b5493a",
    "cream": "e1bd91",
    "blue": "345cbd",
    "gold": "d89437",
    "moss": "598154",
    "copper": "ab6447",
    "potting": "654b7b",
    "arbor": "196d72",
    "upper": "d54b44",
    "lower": "168e95",
    "gauge": "bd9134",
    "water": "459e99",
    "trace": "e0e7ed",
    "mundane": "475159",
    "opening": "212b35",
}

ORIGINALS = tuple(range(1, 9))
PRIVATE = tuple(range(9, 9 + len(ORIGINALS) ** 2))
SIZE = (1280, 880)
QUERY = "whole_mouth_below_isolated_equilibrium"
OPTIONS = {letter: f"Inspection mouth {letter}" for letter in "ABCD"}
QUESTION = (
    "Before draining, the tanks held still water, their vents were open, and their "
    "bottom pipes were full and open. Matching tags identify pipe ends across "
    "service areas. At each station every inlet connects to one outlet, with no "
    "tees or joins. The Path Overpass pipes stay fixed and the camera stays upright "
    "when the cover is removed.\n\n"
    "The sight-tube readings are from before draining. The tank and sill surveys "
    "are straight-on, with each colored sill datum at the same elevation across "
    "views. Each pair of longer ruler marks is 1 m apart. The tanks stayed in place "
    "after draining, and their lettered mouths had been tightly capped. Which "
    "mouths had the highest point of their inner edge strictly below the waterline "
    "in their own tank before draining? Select all that apply. One or more may be "
    "correct."
)
ROOMS = (0.0, 5.0, 10.0, 15.0, 20.0, 26.0, 32.0)
WIDTHS = (3.98, 3.65, 3.65, 3.65, 5.15, 5.42, 5.42, 1.54)
STAGES = (
    (("red", "cream"), ("blue", "gold")),
    (("blue", "gold"), ("moss", "copper")),
    (("moss", "copper"), ("potting", "arbor")),
)
COLLARS = {"arbor": "AD", "potting": "BC"}
COLLAR_X = (-0.72, 0.54)
RIM_RADIUS = 0.135
PIPE_RADIUS = 0.022
SOURCE_VENT = 2150
RECEIVER_VENT = 3150
WATER_X = (-0.51, 1.05)
SUPPLY_X = (-0.82, 0.74)
SOURCE_GAUGE_X = -0.03
MOUTH_GAUGE_X = -1.63
CROSS_GAUGE_X = 0.13
MEASURE_Y = -0.436


@dataclass(frozen=True)
class World:
    upper: int = 2000
    lower: int = 1200
    water: tuple[int, int] = (1600, 900)
    swaps: tuple[bool, bool, bool] = (False, True, False)
    rims: tuple[int, int, int, int] = (2070, 1950, 1320, 1380)
    middle_inlets_reversed: bool = False

    def route(self: Self, source: int) -> tuple[int, ...]:
        stages = [source]
        for swap in self.swaps:
            stages.append(stages[-1] ^ swap)
        return tuple(stages)

    def acquired(self: Self, receiver: int) -> int:
        return next(source for source in (0, 1) if self.route(source)[-1] == receiver)

    def surface(self: Self, receiver: int) -> int:
        return self.upper - self.lower + self.water[self.acquired(receiver)]

    def answer(self: Self) -> str:
        return "".join(
            letter
            for letter in OPTIONS
            if self.rims["ABCD".index(letter)] < self.surface(int(letter in "AD"))
        )


BASE = World()
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, water=(1050, 900)),
    "omit_2": replace(BASE, swaps=(True, True, False)),
    "omit_3": replace(BASE, swaps=(False, False, False), middle_inlets_reversed=True),
    "omit_4": replace(BASE, swaps=(False, True, True)),
    "omit_5": replace(BASE, upper=2490),
    "omit_6": replace(BASE, rims=(2780, 1950, 1320, 1380)),
    "omit_7": replace(BASE, rims=(2070, 1430, 1320, 1380)),
    "omit_8": replace(BASE, swaps=(False, False, False)),
}
TWIN = "omit_8"


def role_world(variant: str, identifier: int) -> tuple[int, str]:
    if identifier in ORIGINALS:
        return identifier, "base" if variant == "base" else TWIN
    if variant != "base" or identifier not in PRIVATE:
        raise ValueError("Unexpected private water-court view.")
    omission, role = divmod(identifier - len(ORIGINALS) - 1, len(ORIGINALS))
    return role + 1, f"omit_{omission + 1}"


def film(role: int, world: World) -> tuple[float, float, float]:
    if role == 8:
        return film(3, world)
    origins = (
        world.upper / 1000,
        world.upper / 1000,
        0.50,
        0.65,
        world.lower / 1000,
        world.lower / 1000,
        world.lower / 1000,
    )
    z = origins[role - 1] + (1.14, -0.11, 1.29, 1.29, 0.82, 1.62, 1.62)[role - 1]
    return ROOMS[role - 1], -8.0, z


def view(identifier: int) -> View:
    role = role_world("base", identifier)[0]
    eye = film(role, BASE)
    return View(
        identifier,
        f"Station {role}, capture {identifier}",
        eye,
        (eye[0], 0, eye[2]),
        55,
    )


def plate_depth(stage: int, world: World) -> float:
    return (world.upper / 1000 - 1.42, 0.5, 0.65)[stage]


def plate_curve(stage: int, inlet: int, world: World) -> np.ndarray:
    """One physical front/rear course. A crossed pair is separated in depth."""
    t = np.linspace(0, 1, 321)
    u = np.clip((t - 0.30) / 0.40, 0, 1) if stage == 1 else t
    eased = u * u * (3 - 2 * u)
    outlet = inlet ^ world.swaps[stage]
    entry = inlet ^ (stage == 1 and world.middle_inlets_reversed)
    offset = plate_depth(stage, world)
    row = (1.51, 1.08) if stage < 2 else (1.08, 1.51)
    z = offset + row[entry] + (row[outlet] - row[entry]) * eased
    depth = -0.155 - (0.198 * np.sin(pi * t) ** 2 if entry == 0 else np.zeros_like(t))
    x = ROOMS[stage + 1] - 1.05 + 2.10 * t
    return np.column_stack((x, depth, z))


def source_port(index: int, world: World) -> Point:
    return SUPPLY_X[index], 0.23, world.upper / 1000 + 0.095


def receiver_port(index: int, world: World) -> Point:
    return ROOMS[5 if index else 6], 0.20, world.lower / 1000 + 0.085


def connector(first: Point, second: Point, lane: float, rise: float = 0) -> np.ndarray:
    """Bring a continuous single conduit around the back of masonry returns."""
    a, b = np.asarray(first), np.asarray(second)
    t = np.linspace(0, 1, 361)
    eased = t * t * (3 - 2 * t)
    y = a[1] + (b[1] - a[1]) * eased + lane * np.sin(pi * t) ** 2
    z = a[2] + (b[2] - a[2]) * eased + rise * np.sin(pi * t) ** 2
    x = np.linspace(a[0], b[0], 361)
    return np.column_stack((x, y, z))


def conduit(world: World, source: int) -> tuple[np.ndarray, list[tuple[int, int]]]:
    route = world.route(source)
    plates = [plate_curve(i, route[i], world) for i in range(3)]
    lane = 1.25 + 0.62 * source
    origin = source_port(source, world)
    previous = (origin[0], 0.458, origin[2])
    first_port = np.linspace(origin, previous, 31)
    chunks = [first_port[:-1]]
    plate_ranges = []
    length = len(first_port) - 1
    for stage, plate in enumerate(plates):
        rise = -0.25 if stage == 0 and source == 1 else 0
        bypass = connector(previous, tuple(plate[0]), lane, rise)
        chunks.extend((bypass[:-1], plate))
        start = length + len(bypass) - 1
        length = start + len(plate)
        plate_ranges.append((start, length))
        previous = tuple(plate[-1])
    finish = receiver_port(route[-1], world)
    elbow = (finish[0], 0.458, finish[2])
    bypass = connector(previous, elbow, lane, 0.24 if route[-1] else -0.24)
    chunks.extend((bypass[1:], np.linspace(elbow, finish, 31)[1:]))
    return np.concatenate(chunks), plate_ranges


def waypoints(world: World, plate: int) -> dict[str, Point]:
    marks = {}
    for index in range(2):
        points = plate_curve(plate, index, world)
        marks[STAGES[plate][0][index]] = tuple(points[17])
        marks[STAGES[plate][1][index ^ world.swaps[plate]]] = tuple(points[-18])
    return marks


def physical(world: World) -> Record:
    first, _ = conduit(world, 0)
    second, _ = conduit(world, 1)
    nearest = min(
        float(np.linalg.norm(chunk[:, None, :] - second[None, :, :], axis=2).min())
        for chunk in np.array_split(first, 28)
    )
    # Every point on a polyline is within half a local step of a sampled endpoint.
    longest = (
        sum(
            float(np.linalg.norm(np.diff(line, axis=0), axis=1).max())
            for line in (first, second)
        )
        / 2
    )
    separation = nearest - longest - 2 * PIPE_RADIUS
    highest = max(float(first[:, 2].max()), float(second[:, 2].max())) + PIPE_RADIUS
    source_surfaces = [world.upper + value for value in world.water]
    through_wet = min(source_surfaces) - 1000 * highest
    vents = min(
        SOURCE_VENT - max(world.water),
        RECEIVER_VENT - max(world.surface(i) for i in range(2)),
    )
    if min(through_wet, vents, separation * 1000) <= 0:
        raise ValueError(
            f"Invalid water court physical state: {separation} {through_wet} {vents} {world}."
        )
    datum_delta = world.upper - world.lower
    return {
        "upper_mm": world.upper,
        "lower_mm": world.lower,
        "datum_delta_mm": datum_delta,
        "sources_mm": list(world.water),
        "mouth_tops_mm": list(world.rims),
        "swaps": list(world.swaps),
        "middle_inlets_reversed": world.middle_inlets_reversed,
        "disjoint_passage_clearance_mm": round(1000 * separation, 4),
        "full_passage_submergence_mm": round(through_wet, 4),
        "vent_headroom_mm": vents,
        "highest_passage_mm": round(highest * 1000),
        "receivers_mm": [world.surface(i) for i in range(2)],
        "answer": world.answer(),
    }


def geometry() -> Record:
    return {
        "worlds": {key: physical(world) for key, world in WORLDS.items()},
        "ruler_mm": 1000,
    }
