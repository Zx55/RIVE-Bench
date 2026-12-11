"""The four cumulative-ascent profiles for the garden boardwalks."""

from dataclasses import dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Z0 = 0.58
START = (-7.2, -5.60, -3.95, -2.27, -0.42)
FINISH = (0.42, 2.27, 3.95, 5.60, 7.2)
X = (4.55, 1.52, -1.52, -4.55)
START_SIGN_Y = -7.75
LANTERN_LEVELS = (Z0 + 0.095, Z0 + 2.065)
WORLDS = ("base", "without_first", "without_second", "without_plan")
VIEWS = ("plan", "first", "second", "gentle", "oracle")
CASE_ID = "garden_walk_ascent"
TITLE = "Garden walks to the gazebo"
QUESTION = "Which walk gains the least height in total on the way to the gazebo? Add each rise and ignore descents."
QUERY = "which_walk_has_least_total_positive_ascent"
OPTIONS = {"A": "Linden", "B": "Willow", "C": "Alder", "D": "Rowan"}
LABELS = {"base": "D", "without_first": "B", "without_second": "A", "without_plan": "C"}
CAPTURE_WORLDS = {"base": "base", "twin": "without_first"}

CAMERAS = {
    "plan": ((0, -8.20, 12), (0, 0, 0), 11.09, (1320, 248)),
    "first": ((13.0, -3.68, 14.7), (0, -3.68, 0.61), 9.5, (1070, 1300)),
    "second": ((13.0, 3.68, 14.7), (0, 3.68, 0.61), 9.5, (1070, 1300)),
    "gentle": ((6.5, -6.78, 2.57), (4.56, -6.78, 0.63), 3.34, (1060, 748)),
    "oracle": ((13.0, 0, 14.7), (0, 0, 0.61), 17.65, (1400, 762)),
}


@dataclass(frozen=True)
class Walk:
    name: str
    edge: str
    x: float
    first: tuple[float, ...]
    second: tuple[float, ...]

    def course(self) -> tuple[tuple[float, float], ...]:
        grades = tuple(zip(START, self.first, strict=True))
        grades += tuple(zip(FINISH, self.second, strict=True))
        return ((-8.05, Z0), *(tuple((y, Z0 + z) for y, z in grades)), (7.24, Z0))

    def totals(self) -> tuple[int, int]:
        return tuple(
            round(sum(max(0, b - a) for a, b in zip(grade, grade[1:])) * 1000)
            for grade in (self.first, self.second)
        )


BASE = (
    Walk("Linden", "blue", X[0], (0, 0.06, 0.12, 0.06, 0), (0, 0.70, 0.10, 0.65, 0)),
    Walk("Willow", "clay", X[1], (0, 0.38, 1.20, 0.50, 0), (0, 0, 0, 0, 0)),
    Walk("Alder", "moss", X[2], (0, 0.16, -0.16, 0.16, 0), (0, 0.18, -0.18, 0.18, 0)),
    Walk("Rowan", "ochre", X[3], (0, 0.34, 0.16, 0.16, 0), (0, 0.29, -0.08, 0.08, 0)),
)


def walks(world: str) -> tuple[Walk, ...]:
    a, b, c, d = BASE
    if world == "without_first":
        return a, replace(b, first=(0, 0.38, 0.47, 0.24, 0)), c, d
    if world == "without_second":
        return replace(a, second=(0, 0.34, -0.04, 0.04, 0)), b, c, d
    if world == "without_plan":
        return a, b, replace(c, name="Rowan"), replace(d, name="Alder")
    return BASE


def geometry() -> Record:
    return {
        "worlds": {
            world: {
                "walks": {
                    letter: {
                        "edge": r.edge,
                        "x_mm": round(r.x * 1000),
                        "heights_mm": {
                            side: [round(h * 1000) for h in seq]
                            for side, seq in (("first", r.first), ("second", r.second))
                        },
                    }
                    for letter, name in OPTIONS.items()
                    for r in walks(world)
                    if r.name == name
                },
                "answer": LABELS[world],
            }
            for world in WORLDS
        },
        "lantern_span_mm": round((LANTERN_LEVELS[1] - LANTERN_LEVELS[0]) * 1000),
        "joint_y_mm": {
            side: [round(y * 1000) for y in pos]
            for side, pos in (("first", START), ("second", FINISH))
        },
        "shared_walk_level_mm": round(Z0 * 1000),
    }


def view(index: int, role: str) -> View:
    eye, aim, _, _ = CAMERAS[role]
    return View(index, role, eye, aim, 45, role)
