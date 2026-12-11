"""The river approach and four viewing stations."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Scene = Literal["primary", "mirror", "low", "no-overview"]
Vec3 = tuple[float, float, float]
Color = tuple[int, int, int]
SHORE_START: Vec3 = (0, -8, 0.72)
EXPOSED_END_Y = -4
COVER_END_Y = 3.15


@dataclass(frozen=True)
class Station:
    name: str
    end: Vec3
    gap: tuple[float, float]

    @property
    def eye(self) -> Vec3:
        x, y, z = self.end
        return x, y, z + 1.40

    @property
    def screen_y(self) -> float:
        return self.end[1] + 1.4


@dataclass(frozen=True)
class Canoe:
    letter: str
    x: tuple[float, float]
    y: float
    color: Color

    @property
    def endpoints(self) -> tuple[Vec3, Vec3]:
        return ((self.x[0], self.y, 0.23), (self.x[1], self.y, 0.23))


STATIONS = (
    Station("upper_west", (-3, 4, 3.04), (-3.35, -2.52)),
    Station("upper_east", (3, 4, 3.04), (2.45, 3.47)),
    Station("lower_east", (3.5, 6, 0.82), (3.80, 4.60)),
    Station("lower_west", (-3.5, 6, 0.82), (-4.30, -3.05)),
)
CANOES = (
    Canoe("A", (-4.0, -0.65), 17.0, (209, 106, 36)),
    Canoe("B", (5.0, 8.95), 16.2, (229, 222, 195)),
    Canoe("D", (2.10, 5.40), 17.9, (217, 180, 40)),
    Canoe("C", (9.10, 12.20), 18.8, (45, 118, 68)),
)
WALL_TOP = 1.96


def boats_for(state: Scene) -> tuple[Canoe, ...]:
    if state != "no-overview":
        return CANOES
    orange, white, yellow, green = CANOES
    return (
        orange,
        Canoe(white.letter, yellow.x, yellow.y, white.color),
        Canoe(yellow.letter, white.x, white.y, yellow.color),
        green,
    )


def target(state: Scene) -> Station:
    return STATIONS[0 if state == "mirror" else 2 if state == "low" else 1]


def interpolate(endpoint: Vec3, row: float) -> Vec3:
    sx, sy, sz = SHORE_START
    x, y, z = endpoint
    portion = (row - sy) / (y - sy)
    return sx + portion * (x - sx), row, sz + portion * (z - sz)


def rational(value: float) -> Fraction:
    return Fraction(str(round(value, 6)))


def at_screen(station: Station, endpoint: Vec3) -> tuple[Fraction, Fraction]:
    sx, sy, sz = map(rational, station.eye)
    ex, ey, ez = map(rational, endpoint)
    t = (rational(station.screen_y) - sy) / (ey - sy)
    return sx + t * (ex - sx), sz + t * (ez - sz)


def visible(station: Station, canoe: Canoe) -> bool:
    left, right = map(rational, station.gap)
    lower = rational(station.end[2])
    upper = lower + rational(WALL_TOP)
    return all(
        left < x < right and lower < z < upper
        for x, z in (at_screen(station, endpoint) for endpoint in canoe.endpoints)
    )


CASE_ID = "river_boardwalk"
TITLE = "River boardwalk viewing gaps"
QUERY = "boardwalk_canoe_sight"
QUESTION = (
    "A boardwalk ramp continues straight at the same slope under the shelter. "
    "At the landing it reaches, stand with your eye at the center of the round sight ring. "
    "Which canoe can you see end to end through that landing’s viewing gap? Choose one."
)
OPTIONS = {
    "A": "The orange canoe",
    "B": "The white canoe",
    "C": "The green canoe",
    "D": "The yellow canoe",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
STATES: dict[str, Scene] = {"base": "primary", "twin": "mirror"}
PRIVATE: dict[int, tuple[int, Scene]] = {
    5: (5, "primary"),
    6: (6, "primary"),
    11: (2, "low"),
    12: (3, "low"),
    13: (4, "low"),
    16: (6, "low"),
    31: (1, "no-overview"),
    32: (2, "no-overview"),
    34: (4, "no-overview"),
    36: (6, "no-overview"),
}


def role_for(variant: str, view_id: int) -> tuple[int, Scene]:
    if view_id in PRIVATE:
        return PRIVATE[view_id]
    return view_id, STATES[variant]


def camera_setup(role: int, state: Scene) -> tuple[Vec3, Vec3, float, int, int]:
    views = {
        1: ((34, -6, 1.90), (0.5, -6, 1.90), 3.406, 1050, 620),
        2: ((0.1, -2.58, 11.0), (0.1, -2.58, 0.15), 12.4, 1260, 1000),
        3: ((1.6, 18.5, 23.0), (2.0, 10.2, 1.10), 44, 1370, 1050),
        4: ((8.25, 9.42, 1.88), (3.63, 6.68, 1.57), 30, 1050, 850),
        5: ((17, 11.5, 6.0), (0.5, 4.8, 1.9), 31, 1250, 850),
    }
    if role in views:
        return views[role]
    ring = target(state)
    eye = ring.eye
    return eye, (eye[0] + (sum(ring.gap) / 2 - eye[0]) * 8, 17.4, 0.4), 31, 1100, 925


def view(view_id: int) -> View:
    role, state = role_for("base", view_id)
    eye, aim, _, _, _ = camera_setup(role, state)
    return View(view_id, f"Boardwalk camera {view_id:02d}", eye, aim, 32)


def mm(coordinate: float) -> int:
    return round(coordinate * 1000)


def state_record(state: Scene) -> Record:
    station = target(state)
    x, y, z = station.end
    sx, sy, sz = SHORE_START
    return {
        "target_ix": STATIONS.index(station),
        "run_vector_mm": [mm(x - sx), mm(y - sy), mm(z - sz)],
        "boats": {
            boat.letter: [list(map(mm, endpoint)) for endpoint in boat.endpoints]
            for boat in boats_for(state)
        },
        "answer": "".join(
            boat.letter for boat in boats_for(state) if visible(station, boat)
        ),
    }


def geometry() -> Record:
    return {
        "start_mm": list(map(mm, SHORE_START)),
        "stations": [
            {
                "landing_mm": list(map(mm, station.end)),
                "eye_mm": list(map(mm, station.eye)),
                "gap_mm": list(map(mm, station.gap)),
                "screen_y_mm": mm(station.screen_y),
                "deck_z_mm": mm(station.end[2]),
                "top_z_mm": mm(station.end[2] + WALL_TOP),
            }
            for station in STATIONS
        ],
        "screen_half_depth_mm": 82,
        "states": {name: state_record(state) for name, state in STATES.items()},
        "controls": {state: state_record(state) for state in ("low", "no-overview")},
    }
