"""Shared coordinates for the Ginkgo Court prototype and its interventions."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Pot = Literal["glazed", "clay"]
Scene = Literal["primary", "identity", "geometry", "left-omitted", "right-omitted"]
Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]

GROUND = (182, 171, 145)
WOOD = (154, 113, 73)
WOOD_DARK = (108, 77, 54)
CLAY = (178, 79, 44)
GLAZED = (35, 114, 80)
RIBBON = (221, 26, 33)


@dataclass(frozen=True)
class Trellis:
    x: float
    left: Pot
    right: Pot

    @property
    def center(self) -> Vec2:
        return self.x, 5.0


@dataclass(frozen=True)
class Bench:
    letter: str
    x: float
    color: Color

    @property
    def front_center(self) -> Vec2:
        return self.x, -4.0


@dataclass(frozen=True)
class Bed:
    west: float
    east: float
    south: float
    north: float

    @property
    def center(self) -> Vec2:
        return (self.west + self.east) / 2, (self.south + self.north) / 2


TRELLISES = (
    Trellis(-6, "glazed", "glazed"),
    Trellis(-2, "clay", "clay"),
    Trellis(2, "glazed", "clay"),
    Trellis(6, "clay", "glazed"),
)
BENCHES = (
    Bench("A", -6, (40, 102, 153)),
    Bench("B", -2, (217, 156, 43)),
    Bench("C", 2, (150, 52, 48)),
    Bench("D", 6, (60, 109, 58)),
)
BEDS = (
    Bed(-1.6, -0.15, 1.4, 2.8),
    Bed(1.6, 2.45, -0.35, 1.40),
)


def target_index(scene: Scene) -> int:
    return {"identity": 3, "left-omitted": 1, "right-omitted": 0}.get(scene, 2)


def beds_for(scene: Scene) -> tuple[Bed, ...]:
    return BEDS[1:] if scene == "geometry" else BEDS


def ratio(value: float) -> Fraction:
    return Fraction(str(value))


def segment_hits(
    start: Vec2,
    finish: Vec2,
    bed: Bed,
) -> bool:
    start_x, start_y = map(ratio, start)
    end_x, end_y = map(ratio, finish)
    south, north = ratio(bed.south), ratio(bed.north)
    west, east = ratio(bed.west), ratio(bed.east)
    segment_dx = end_x - start_x
    segment_dy = end_y - start_y
    at_south = start_x + segment_dx * (south - start_y) / segment_dy
    at_north = start_x + segment_dx * (north - start_y) / segment_dy
    return max(at_south, at_north) >= west and min(at_south, at_north) <= east


def clear_benches(trellis: Trellis, beds: tuple[Bed, ...]) -> str:
    return "".join(
        bench.letter
        for bench in BENCHES
        if not any(
            segment_hits(bench.front_center, trellis.center, bed) for bed in beds
        )
    )


CASE_ID = "ginkgo_trellis"
TITLE = "Ribbon trellis at Ginkgo Court"
QUERY = "trellis_bench_segments"
QUESTION = (
    "From which benches could you walk straight to the middle of the trellis opening "
    "with the red bow without crossing a raised flower bed? Start at the center of each "
    "bench's front edge. Select all that apply. One or more may be correct."
)
OPTIONS = {
    "A": "The blue bench",
    "B": "The yellow bench",
    "C": "The red bench",
    "D": "The green bench",
}
CORE = (1, 3, 4)
RELEASE = (1, 2, 3, 4)
STATES: dict[str, Scene] = {"base": "primary", "twin": "identity"}
CONTROLS: dict[int, tuple[int, Scene]] = {
    11: (2, "left-omitted"),
    12: (3, "left-omitted"),
    13: (4, "left-omitted"),
    21: (1, "right-omitted"),
    22: (2, "right-omitted"),
    23: (3, "right-omitted"),
    31: (1, "geometry"),
    32: (2, "geometry"),
    34: (4, "geometry"),
}


def camera_setup(role: int, state: Scene) -> tuple[Vec3, Vec3, float, int, int]:
    x, y = TRELLISES[target_index(state)].center
    if role == 1:
        return (x - 0.67, y - 2.77, 1.36), (x - 0.67, y, 1.36), 54, 880, 950
    if role == 2:
        return (6, 7.96, 1.51), (6, 5, 1.30), 57, 1000, 850
    if role == 3:
        return (0, -13.6, 13.6), (0, 0.17, 0.0), 43, 1180, 1003
    return (x + 0.67, y - 2.77, 1.36), (x + 0.67, y, 1.36), 54, 880, 950


def state_for(variant: str, view_id: int) -> tuple[int, Scene]:
    if view_id in CONTROLS:
        return CONTROLS[view_id]
    return view_id, STATES[variant]


def view(view_id: int) -> View:
    role, state = state_for("base", view_id)
    eye, aim, _, _, _ = camera_setup(role, state)
    return View(view_id, f"Court photograph {view_id:02d}", eye, aim, 38)


def point_int(point: Vec2) -> list[int]:
    return [round(component * 1000) for component in point]


def geometry() -> Record:
    return {
        "camera_pool": list(RELEASE),
        "core": list(CORE),
        "trellises": [
            {"center_mm": point_int(arch.center), "pots": [arch.left, arch.right]}
            for arch in TRELLISES
        ],
        "benches_mm": [point_int(bench.front_center) for bench in BENCHES],
        "states": {variant: state_record(state) for variant, state in STATES.items()},
        "controls": {
            state: state_record(state)
            for state in ("left-omitted", "right-omitted", "geometry")
        },
    }


def state_record(state: Scene) -> Record:
    beds = beds_for(state)
    return {
        "marked_arch": target_index(state),
        "bed_mm": [
            [
                round(1000 * value)
                for value in (bed.west, bed.east, bed.south, bed.north)
            ]
            for bed in beds
        ],
        "answer": clear_benches(TRELLISES[target_index(state)], beds),
    }
