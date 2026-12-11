"""Stable world descriptions and physical checks for the displacement fixture."""

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

QUERY = "planter_dip"
OPTIONS = {key: f"Socket {key}" for key in "ABCD"}
QUESTION = (
    "The same fixed level-window camera records the still water before and after "
    "the sealed rectangular stone is fully submerged on its bottom face. The tank "
    "has vertical sides and a rectangular interior. The stone is the only addition "
    "and no water is lost. The survey photos are parallel projections and the "
    "rulers show centimetres.\n\n"
    "On the work board, set the stone on that same face with the bottom edge of its "
    "pictured front face against the fence's right side. Slide it until the "
    "footprint center is on the row of sockets. Which socket is nearest that center "
    "in plan view? Choose one."
)
SOURCE = (1, 2, 3, 4, 5)
PRIVATE = tuple(10 * state + role for state in range(1, 6) for role in SOURCE)
SHAPE = (1440, 1000)
TANK_HEIGHT = 320
STONE_LEFT = 90
STONE_FRONT = 28
WINDOW = (8, 83, 119, 308)
BOARD_FOOTPRINT = (-90, 290, -185, 185)
CAMERAS = {
    1: ((241, 143, 991), (241, 143, 0), 602),
    2: ((57, -900, 212), (57, 0, 212), 315),
    3: ((57, -900, 212), (57, 0, 212), 315),
    4: ((156, -900, 64), (156, 0, 64), 408),
    5: ((106, 0, 929), (106, 0, 0), 285),
}
ROLES = {
    1: "Dry rectangular tank interior",
    2: "Side window before immersion",
    3: "Side window after immersion",
    4: "Front face of the footing stone",
    5: "Work board fence and socket centers",
}


@dataclass(frozen=True)
class World:
    name: str = "base"
    tank_length: int = 450
    tank_depth: int = 300
    before: int = 200
    after: int = 250
    face_length: int = 300
    face_height: int = 150
    pads: tuple[int, int, int, int] = (20, 46, 78, 117)

    @property
    def volume(self: Self) -> int:
        return self.tank_length * self.tank_depth * (self.after - self.before)

    @property
    def area(self: Self) -> int:
        return self.face_length * self.face_height

    @property
    def depth(self: Self) -> Fraction:
        return Fraction(self.volume, self.area)

    @property
    def answer(self: Self) -> str:
        center = self.depth / 2
        return min(
            zip(OPTIONS, self.pads, strict=True), key=lambda pair: abs(pair[1] - center)
        )[0]

    def check(self: Self) -> Record:
        if not (0 < self.face_height < self.before < self.after < TANK_HEIGHT):
            raise ValueError(
                "The immersion and rectangular tank height must be feasible."
            )
        if (
            STONE_LEFT + self.face_length >= self.tank_length
            or STONE_FRONT + self.depth >= self.tank_depth
        ):
            raise ValueError(
                "An authorized footing stone needs clearance inside the tank."
            )
        if STONE_LEFT <= WINDOW[1] or self.after - self.face_height < 100:
            raise ValueError(
                "The stone is too close to the direct level window or free surface."
            )
        _, xmax, ymin, ymax = BOARD_FOOTPRINT
        if self.depth >= xmax or self.face_length >= ymax - ymin:
            raise ValueError("The stone must fit on the placement board.")
        distances = [abs(x - self.depth / 2) for x in self.pads]
        if len(set(distances)) != len(OPTIONS):
            raise ValueError("The closest socket comparison must be strict.")
        free_before = self.tank_length * self.tank_depth * self.before
        free_after = self.tank_length * self.tank_depth * self.after - self.volume
        assert free_before == free_after
        return {
            "submersion_mm": self.after - self.face_height,
            "space_from_window_mm": STONE_LEFT - WINDOW[1],
            "retained_water_volume_mm3": free_before,
            "paver_volume_mm3": self.volume,
            "rear_clearance_mm": float(self.tank_depth - STONE_FRONT - self.depth),
            "stone_depth_mm": [self.depth.numerator, self.depth.denominator],
            "center_mm": float(self.depth / 2),
            "socket_distances_mm": list(map(float, distances)),
        }


BASE = World()
WORLDS = (
    BASE,
    replace(BASE, name="without_1", tank_depth=200),
    replace(BASE, name="without_2", before=220),
    replace(BASE, name="without_3", after=280),
    replace(BASE, name="without_4", face_length=190),
    replace(BASE, name="without_5", pads=(20, 78, 46, 117)),
)


def geometry() -> Record:
    return {
        "capture_shape": list(SHAPE),
        "tank_height_mm": TANK_HEIGHT,
        "stone_placement_mm": [STONE_LEFT, STONE_FRONT],
        "front_wall_window_xz_mm": list(WINDOW),
        "work_board_extent_xy_mm": list(BOARD_FOOTPRINT),
        "worlds": {
            w.name: {
                "tank_inside_spans_mm": [w.tank_length, w.tank_depth],
                "water_levels_mm": [w.before, w.after],
                "paver_front_dimensions_mm": [w.face_length, w.face_height],
                "socket_center_offsets_mm": list(w.pads),
                "answer": w.answer,
                "checks": w.check(),
            }
            for w in WORLDS
        },
    }


def role_world(variant: str, view: int) -> tuple[int, World]:
    role = view % 10
    if view > 10:
        return role, WORLDS[view // 10]
    return role, BASE if variant == "base" else WORLDS[3]


def view(number: int) -> View:
    role = number % 10
    eye, aim, _ = CAMERAS[role]
    return View(
        number,
        ROLES[role]
        if number in SOURCE
        else f"Completion {number // 10} · source role {role}",
        tuple(x / 1000.0 for x in eye),
        tuple(x / 1000.0 for x in aim),
        50.0,
    )
