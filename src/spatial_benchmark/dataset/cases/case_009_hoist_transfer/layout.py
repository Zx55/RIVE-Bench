"""Survey, apron and receiving-centre geometry in thousandths of a tile."""

from copy import deepcopy

from spatial_benchmark.dataset.authoring.spec import Record

TILE_M = 0.5
UNIT_M = TILE_M / 1000
FEATURES = ("P1", "P2", "P3", "START", "STOP", "A", "B", "C", "D")
VISIBLE = {
    1: ("P1", "green_3", "green_2"),
    2: ("P2", "green_3", "green_2"),
    3: ("P3", "green_3", "green_2"),
    4: (
        "START",
        "STOP",
        "A",
        "green_3",
        "green_2",
        "amber_3",
        "amber_2",
        "violet_3",
        "violet_2",
    ),
    5: ("A", "B", "START", "amber_3", "amber_2"),
    6: ("C", "D", "violet_3", "violet_2"),
}
MARKS_BY_VIEW = {
    1: ("P1",),
    2: ("P2",),
    3: ("P3",),
    4: ("START", "STOP"),
    5: ("A", "B"),
    6: ("C", "D"),
}
TIES = {
    "green_3": (-2250, -1000),
    "green_2": (-2250, 1000),
    "amber_3": (680, -3630),
    "amber_2": (2450, -3630),
    "violet_3": (2750, 0),
    "violet_2": (2750, 2000),
}
VIEWS = {
    1: ((-6450, -5800, 235, 5800), (1, 0), 4.0, "01"),
    2: ((-6450, -5800, 235, 5800), (1, 0), 4.0, "02"),
    3: ((-6450, -5800, 235, 5800), (1, 0), 4.0, "03"),
    4: ((-2630, -3890, 2940, 2690), (0, 1), 6.0, "04"),
    5: ((340, -4860, 3390, -1930), (0, -1), 9.0, "05"),
    6: ((2460, -575, 7110, 2650), (1, 0), 7.0, "06"),
}
ALTERNATES = {
    "omit1": (1, (1250, 1250), "P1", (-3500, 5500)),
    "omit2": (2, (-2500, 0), "P2", (-5000, 5000)),
    "omit3": (3, (1250, -1250), "P3", (-3500, -5500)),
    "twin": (4, (0, 0), "STOP", (2000, 0)),
    "omit5": (5, (0, 0), "B", (1950, -4300)),
    "omit6": (6, (0, 0), "D", (3750, 0)),
}


def geometry() -> Record:
    base = {
        "pivot": [0, 0],
        "P1": [0, 5000],
        "P2": [-5000, 0],
        "P3": [0, -5000],
        "START": [1350, -3300],
        "STOP": [2000, 1500],
        "A": [2250, -2300],
        "B": [650, -4300],
        "C": [3250, 700],
        "D": [6650, 1250],
    }
    states = {"base": base}
    for variant, (_, pivot, feature, coord) in ALTERNATES.items():
        state = deepcopy(base)
        state["pivot"] = list(pivot)
        state[feature] = list(coord)
        states[variant] = state
    return {
        "tile_mm": 500,
        "room_extent_in_tiles": [-9, -8, 9, 8],
        "hook_transit_mm": 4900,
        "ties": {name: list(p) for name, p in TIES.items()},
        "states": states,
    }


def relative(a: list[int], b: list[int]) -> tuple[int, int]:
    return a[0] - b[0], a[1] - b[1]


def determinant(a: tuple[int, int], b: tuple[int, int]) -> int:
    return a[0] * b[1] - a[1] * b[0]


def squared(a: tuple[int, int]) -> int:
    return a[0] ** 2 + a[1] ** 2


def verdict(state: Record) -> str:
    rays = {p: relative(state[p], state["pivot"]) for p in FEATURES}
    radii = {squared(rays[p]) for p in FEATURES[:3]}
    if len(radii) != 1 or determinant(rays["START"], rays["STOP"]) <= 0:
        raise ValueError(
            "The declared survey or the counterclockwise minor sweep is invalid."
        )
    radius = radii.pop()
    return "".join(
        pad
        for pad in "ABCD"
        if squared(rays[pad]) <= radius
        and determinant(rays["START"], rays[pad]) >= 0
        and determinant(rays[pad], rays["STOP"]) >= 0
    )
