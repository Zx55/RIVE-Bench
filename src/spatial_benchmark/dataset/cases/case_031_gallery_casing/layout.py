"""Shared gallery dimensions, survey cameras and answer-changing completions."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

QUERY = "core_centroid_nearest_floor_socket"
QUESTION = (
    "The rectangular masonry core fills the casing's width between the inner ends "
    "of two service recesses that extend inward from the end stops. Their lids were "
    "lifted one at a time. The shared square floor grid continues around the "
    "casing, and the brass line lies on its lengthwise centerline. Which floor "
    "socket's center is closest to the core's center in plan view? Choose one."
)
OPTIONS = {letter: f"Socket {letter}" for letter in "ABCD"}
TILE_M = 0.35
CORE_Y = 2000
SITES = ((7800, -1400), (11000, -3600), (12350, -1500), (14400, -1160))
Point = tuple[float, float, float]
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(range(5, 21))


@dataclass(frozen=True)
class World:
    total: int = 28000
    left: int = 5000
    right: int = 11000
    sockets: tuple[tuple[int, int], ...] = SITES

    @property
    def inner_blue(self) -> int:
        return self.total - self.right

    @property
    def centroid_x(self) -> Q:
        return Q(self.left + self.inner_blue, 2)

    def distances(self) -> dict[str, Q]:
        return {
            label: (x - self.centroid_x) ** 2 + (y - CORE_Y) ** 2
            for label, (x, y) in zip(OPTIONS, self.sockets, strict=True)
        }

    def record(self) -> Record:
        distances = self.distances()
        return asdict(self) | {
            "sockets": [list(p) for p in self.sockets],
            "answer": min(distances, key=distances.__getitem__),
        }


BASE = World()
WORLDS = {
    "base": BASE,
    "omit_1": replace(BASE, total=34000),
    "omit_2": replace(BASE, left=1000),
    "omit_3": replace(BASE, right=5000),
    "omit_4": replace(BASE, sockets=(SITES[0], (11000, -1100), SITES[2], SITES[3])),
}


@dataclass(frozen=True)
class Film:
    pixels: tuple[int, int]
    center: tuple[float, float]
    width: float
    eye_offset: Point
    sign: int = 1


FILMS = {
    1: Film((1550, 430), (17.0, 5.12), 1550 / 41, (0, -0.47, 0.88)),
    2: Film((1200, 558), (4.1, 2.11), 1200 / 105, (-0.23, -0.43, 0.88)),
    3: Film((1400, 600), (-5.30, 2.28), 1400 / 103, (0.23, 0.43, 0.88), -1),
    4: Film((1400, 790), (7.7, -0.78), 1400 / 80, (0, -0.47, 0.88)),
}
ROLES = (
    "Closed gallery facing",
    "Green service recess",
    "Blue service recess",
    "Aisle socket chart",
)


def role_and_world(variant: str, view: int) -> tuple[int, str]:
    if view in SOURCE:
        return view, "base" if variant == "base" else "omit_2"
    omit, index = divmod(view - 5, 4)
    return index + 1, f"omit_{omit + 1}"


def pose(role: int, world: World) -> tuple[Point, Point]:
    film = FILMS[role]
    cx, cy = film.center
    if role == 3:
        cx += world.total / 1000
    target = (cx * TILE_M, cy * TILE_M, 0.0)
    eye = tuple(a + b * 8.0 for a, b in zip(target, film.eye_offset, strict=True))
    return (eye[0], eye[1], eye[2]), target


def view(identifier: int) -> View:
    role, name = role_and_world("base", identifier)
    eye, target = pose(role, WORLDS[name])
    label = ROLES[role - 1]
    if identifier in PRIVATE:
        label = f"{name} {label}"
    return View(identifier, label, eye, target, 52)


def geometry() -> Record:
    return {
        "coordinate_units": "millitiles",
        "tile_width_m": TILE_M,
        "core_centerline_y": CORE_Y,
        "casing_width": 4000,
        "worlds": {name: world.record() for name, world in WORLDS.items()},
    }
