"""Geometry and camera roles for the reed-screen patio."""

from dataclasses import dataclass
from math import cos, radians, sin
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Point = tuple[float, float, float]
TILE = 0.35
SIZE = (1500, 1170)
FOCAL = 950
LENS = FOCAL * 36 / SIZE[0]
ROW = 4.0
BLOOM_Z = 3.18
AXIS_PLAY = 0.04
CORE_HALF = 0.105
SCREEN = ((1.50, 6.04), (1.90, 2.10), (1.35, 4.75))
PAD_ROW = -3.5
PAD_CHART_CENTER = (4.0, -3.05, 0.0)
PAD_CHART_WIDTH = 10.37
PAD_COLUMNS = (6050, 1360, 3600, 600)
SOURCE = (1, 2, 3)
PRIVATE = tuple(10 * change + role for change in range(1, 4) for role in SOURCE) + (
    41,
    42,
)
EXPECTED = {"base": "C", "omit_1": "B", "omit_2": "A", "omit_3": "D"}
QUERY = "continuous_occlusion_band_nearest_pad"
QUESTION = (
    "The yellow flower is directly over the center of its stationary pot, which is "
    "on the wall shelf above the row of turquoise studs and between the end studs. "
    "Both level shelf views cover the full possible range of the flower. The reed "
    "panel is its only possible occluder. The teal and rust strips follow the same "
    "tile lines across views. The lettered centers share a line parallel to the "
    "shelf. Which square's center is closest to the pot's center in plan view? "
    "Choose one."
)
OPTIONS = {option: f"Square {option}" for option in "ABCD"}


@dataclass(frozen=True)
class Film:
    eye: Point
    heading: float

    @property
    def target(self: Self) -> Point:
        angle = radians(self.heading)
        return self.eye[0] + sin(angle), self.eye[1] + cos(angle), self.eye[2]


FILMS = (Film((-2.0, -2.0, 3.05), 40.0), Film((10.0, -2.0, 3.05), -40.0))


@dataclass(frozen=True)
class Patio:
    pot_x: int
    pads: tuple[int, int, int, int] = PAD_COLUMNS
    stem_dx: float = 0.0
    stem_dy: float = 0.0

    @property
    def result(self: Self) -> str:
        index = min(range(4), key=lambda i: abs(self.pads[i] - self.pot_x))
        return "ABCD"[index]

    def record(self: Self) -> Record:
        return {
            "pot_x_millitiles": self.pot_x,
            "pad_x_millitiles": list(self.pads),
            "answer": self.result,
        }


STATES = {
    "base": Patio(3650),
    "omit_1": Patio(2200),
    "omit_2": Patio(5800),
    "omit_3": Patio(3650, (6050, 1360, 600, 3600)),
    "edge_1": Patio(2860, stem_dx=AXIS_PLAY, stem_dy=-0.036),
    "edge_2": Patio(4470, stem_dx=-AXIS_PLAY, stem_dy=-0.036),
}


def meters(coord: Point) -> Point:
    x, y, z = coord
    return x * TILE, y * TILE, z * TILE


def role_world(variant: str, identifier: int) -> tuple[int, str]:
    group, role = divmod(identifier, 10)
    if group == 4:
        return role, f"edge_{role}"
    if group:
        return role, f"omit_{group}"
    return role, "omit_1" if variant == "twin" else "base"


def view(identifier: int) -> View:
    role, state = role_world("base", identifier)
    if role < 3:
        film = FILMS[role - 1]
        eye, target = film.eye, film.target
    else:
        target = PAD_CHART_CENTER
        eye = (target[0], target[1], 12.0)
    return View(
        identifier, f"Patio role {role} · {state}", meters(eye), meters(target), LENS
    )


def geometry() -> Record:
    return {
        "description": "Two continuous opaque-screen bounds and a same-row nearest-position query",
        "tile_mm": round(TILE * 1000),
        "support_x_millitiles": [0, 8000],
        "support_y_millitiles": round(ROW * 1000),
        "pad_y_millitiles": round(PAD_ROW * 1000),
        "screen_intervals_millitiles": [
            [round(1000 * p) for p in dim] for dim in SCREEN
        ],
        "pot_prism_tiles": [[-0.34, 8.34], [3.70, 4.30], [1.70, 3.47]],
        "camera_eyes_millitiles": [
            [round(1000 * p) for p in film.eye] for film in FILMS
        ],
        "camera_headings_deg": [film.heading for film in FILMS],
        "core_half_mm": round(CORE_HALF * TILE * 1000),
        "worlds": {
            name: world.record()
            for name, world in STATES.items()
            if not name.startswith("edge")
        },
    }
