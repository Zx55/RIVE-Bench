"""The two hidden deck connections and four walks to a park fountain."""

from dataclasses import dataclass
from math import dist
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

State = Literal["primary", "changed-stripe", "changed-junction", "detoured-walk"]
Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]
SHIFT_Y = 0.35
LANDINGS = ((-3.0, SHIFT_Y), (3.0, SHIFT_Y))
FOUNTAIN = (0.0, 10 + SHIFT_Y)
ENTRANCE_X = (-2.94, 2.94)
ENTRY_Y = -10.65
EXIT_HIGH = 2.48
ENTRY_LOW = 0.13
PLAZA_Z = 0.020


@dataclass(frozen=True)
class Walk:
    mark: str
    endpoint: int
    turn: Vec2
    color: Color


WALKS = (
    Walk("A", 0, (-3, 4 + SHIFT_Y), (53, 118, 112)),
    Walk("B", 0, (-5.6, 1.25 + SHIFT_Y), (154, 76, 56)),
    Walk("C", 1, (3, 4 + SHIFT_Y), (82, 99, 154)),
    Walk("D", 1, (5.6, 1.25 + SHIFT_Y), (185, 141, 67)),
)


def entrance_high(state: State) -> bool:
    return state == "changed-stripe"


def landing_of_low(state: State) -> int:
    return int(state == "changed-junction")


def landing_start(state: State) -> int:
    return landing_of_low(state) ^ int(entrance_high(state))


def path(state: State, walk: Walk) -> tuple[Vec2, ...]:
    side = -1 if walk.endpoint == 0 else 1
    if walk.mark in "BD":
        return (LANDINGS[walk.endpoint], walk.turn, (side * 5.6, 5 + SHIFT_Y), FOUNTAIN)
    middle = (
        ()
        if state != "detoured-walk" or walk.mark != "A"
        else (
            (-0.15, 4 + SHIFT_Y),
            (-0.15, 6.30 + SHIFT_Y),
            (-2.78, 6.30 + SHIFT_Y),
            (-0.15, 8.40 + SHIFT_Y),
        )
    )
    return (LANDINGS[walk.endpoint], walk.turn, *middle, FOUNTAIN)


def distance(route: tuple[Vec2, ...]) -> float:
    return sum(dist(a, b) for a, b in zip(route[:-1], route[1:], strict=True))


def answer(state: State) -> str:
    valid = [walk for walk in WALKS if walk.endpoint == landing_start(state)]
    return min(valid, key=lambda w: distance(path(state, w))).mark


CASE_ID = "arcade_fountain"
TITLE = "The arcade fountain walk"
QUERY = "registered_shortest_walk"
QUESTION = (
    "Follow the deck from the striped doorway. Each deck stays level between its two doorways. "
    "From the landing where you reach the plaza, take the shortest route to the fountain along "
    "the centers of the brick walks. The square paving stones are 1 m across. "
    "Which bench will you pass? Choose one."
)
OPTIONS = {
    "A": "The teal bench",
    "B": "The terracotta bench",
    "C": "The blue bench",
    "D": "The ochre bench",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
STATES: dict[str, State] = {"base": "primary", "twin": "detoured-walk"}
PRIVATE: dict[int, tuple[int, State]] = {
    **{10 + role: (role, "changed-stripe") for role in (1, 2, 3, 4)},
    **{20 + role: (role, "changed-junction") for role in (1, 2, 3, 4)},
}
RIM_RADIUS_MM = 1180
POSITION_BOUND_MM = 20


def role_for(variant: str, identifier: int) -> tuple[int, State]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((0, -19.06, 2.63), (0, -10.67, 2.42), 45, 1420, 940),
        2: ((0, 6.70, 2.27), (0, -1.72, 1.23), 44, 1460, 950),
        3: ((0, 5.55, 14), (0, 5.55, 0), 12.38, 1600, 1080),
        4: ((-4.08, 0.30, 1.70), (-5.91, 1.70, 0.49), 46, 1180, 950),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Arcade {identifier:02d}", eye, aim, 36)


def point_int(pp: Vec2) -> list[int]:
    return [round(1000 * value) for value in pp]


def geometry_row(state: State) -> Record:
    return {
        "stripe_high": entrance_high(state),
        "low_landing": landing_of_low(state),
        "paths": {
            walk.mark: {
                "landing": walk.endpoint,
                "vertices_mm": [point_int(v) for v in path(state, walk)],
            }
            for walk in WALKS
        },
        "answer": answer(state),
    }


def geometry() -> Record:
    return {
        "states": {key: geometry_row(state) for key, state in STATES.items()},
        "controls": {
            state: geometry_row(state)
            for state in ("changed-stripe", "changed-junction")
        },
        "level_mm": [round(1000 * ENTRY_LOW), round(1000 * EXIT_HIGH)],
        "rim_radius_mm": RIM_RADIUS_MM,
        "coordinate_radius_mm": POSITION_BOUND_MM,
        "paving_tile_side_mm": 1000,
    }
