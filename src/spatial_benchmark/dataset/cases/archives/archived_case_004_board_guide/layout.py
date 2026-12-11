"""Private geometry for the three café counter photographs."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

LETTERS = "CBDA"
GROOVES = (20, 270, 520)
PIN = (-560, -110)
DIMPLE_X = 220
SLAB = (-213, -167)
GUIDE_EXTENT = (-230, 253)
SLOT_CENTERS = (-166, -48, 70, 189)
HALF_OPENING = 50
BOARD_WIDTH = 22
FIRST_PHOTO_X = (-720, 140)
SECOND_PHOTO_X = (-120, 770)
FRONT_Z = (209, 694)
PLAN_X = (-680, 360)
PLAN_Y = (-275, 675)

RGB = tuple[int, int, int]
Pair = tuple[int, int]


@dataclass(frozen=True)
class Board:
    x: Pair
    z: Pair
    face: RGB
    edge: RGB
    grain: RGB


BOARDS = {
    "teal": Board(
        (-982, -278), (106, 461), (60, 127, 129), (32, 78, 82), (70, 139, 136)
    ),
    "walnut": Board(
        (-446, 448), (106, 590), (143, 82, 53), (81, 43, 32), (158, 91, 57)
    ),
    "beech": Board(
        (258, 961), (106, 476), (215, 176, 119), (156, 113, 61), (222, 184, 128)
    ),
}


@dataclass(frozen=True)
class World:
    name: str
    front_to_back: tuple[str, str, str]
    guide_shift: int = 0

    def slot_centers(self: Self) -> tuple[int, ...]:
        return tuple(value + self.guide_shift for value in SLOT_CENTERS)

    def openings(self: Self) -> dict[str, Pair]:
        return {
            label: (center - HALF_OPENING, center + HALF_OPENING)
            for label, center in zip(LETTERS, self.slot_centers(), strict=True)
        }

    def walnut_depth(self: Self) -> int:
        return GROOVES[self.front_to_back.index("walnut")]


WORLDS = (
    World("base", ("teal", "walnut", "beech")),
    World("omit_1", ("walnut", "teal", "beech")),
    World("omit_2", ("teal", "beech", "walnut")),
    World("omit_3", ("teal", "walnut", "beech"), 236),
)
EXPECTED = {"base": "D", "omit_1": "B", "omit_2": "A", "omit_3": "C"}


def at_face(x: int, target_y: int) -> Fraction:
    t = Fraction(x - PIN[0], DIMPLE_X - PIN[0])
    return PIN[1] + t * (target_y - PIN[1])


def verdict(world: World) -> dict[str, float]:
    y = sorted(at_face(x, world.walnut_depth()) for x in SLAB)
    return {
        label: float(min(y[0] - low, high - y[1]))
        for label, (low, high) in world.openings().items()
    }


def validate_world(world: World) -> dict[str, float]:
    assert set(world.front_to_back) == set(BOARDS)
    assert (
        min(b - a for a, b in zip(GROOVES[:-1], GROOVES[1:], strict=True)) > BOARD_WIDTH
    )
    assert FIRST_PHOTO_X[1] < BOARDS["beech"].x[0]
    assert SECOND_PHOTO_X[0] > BOARDS["teal"].x[1]
    assert all(
        FRONT_Z[0] < BOARDS[name].z[1] < min(FRONT_Z[1], BOARDS["walnut"].z[1])
        for name in ("teal", "beech")
    )
    assert PIN[0] < SLAB[0] < SLAB[1] < DIMPLE_X
    openings = tuple(world.openings().values())
    assert all(a[1] < b[0] for a, b in zip(openings[:-1], openings[1:], strict=True))
    assert all(
        GUIDE_EXTENT[0] + world.guide_shift
        < lo
        < hi
        < GUIDE_EXTENT[1] + world.guide_shift
        for lo, hi in openings
    )
    exact = verdict(world)
    assert [choice for choice, margin in exact.items() if margin > 0] == [
        EXPECTED[world.name]
    ]
    return exact


QUERY = "serving_board_guide"
SOURCE = (1, 2, 3)
PRIVATE = (21, 22, 23, 31, 32, 33)
OPTIONS = {letter: f"Opening {letter}" for letter in "ABCD"}
QUESTION = (
    "Three upright serving boards stand in the rack's three parallel grooves, one board per groove. "
    "Images 1 and 2 are straight-on close-ups from the marked customer edge. "
    "The same dark walnut board appears in both, and each photo shows two boards whose outlines overlap. "
    "Each groove has a small brass dimple directly under the walnut board's cord eye when the board is seated in that groove.\n\n"
    "Image 3 looks straight down after the boards were lifted out and an alignment guide was laid across the rack. "
    "The grooves, dimples and large round brass pin stayed in place. "
    "Imagine drawing a straight line from the center of the pin to the center of the dimple in the walnut board's original groove. "
    "Which lettered opening does that line pass all the way through, from one face of the guide to the other? Choose one."
)
FILMS = {
    1: (FIRST_PHOTO_X, FRONT_Z),
    2: (SECOND_PHOTO_X, FRONT_Z),
    3: (PLAN_X, PLAN_Y),
}
VISOR_TOP = 276
GUIDE_Z = (127, 228)
RAIL_TOP = 127
SUPPORT_TOP = 120


def role_world(variant: str, view: int) -> tuple[int, World]:
    role = view % 10
    world_index = (0 if variant == "base" else 1) if view in SOURCE else view // 10
    return role, WORLDS[world_index]


def geometry() -> Record:
    return {
        "grooves_mm": list(GROOVES),
        "boards": {
            name: {"x_mm": list(board.x), "z_mm": list(board.z)}
            for name, board in BOARDS.items()
        },
        "board_thickness_mm": BOARD_WIDTH,
        "pin_mm": list(PIN),
        "dimple_x_mm": DIMPLE_X,
        "guide_x_mm": list(SLAB),
        "guide_z_mm": list(GUIDE_Z),
        "visor_top_mm": VISOR_TOP,
        "films": {str(role): [list(x), list(y)] for role, (x, y) in FILMS.items()},
        "worlds": {
            world.name: {
                "front_to_back": list(world.front_to_back),
                "guide_extent_mm": [
                    point + world.guide_shift for point in GUIDE_EXTENT
                ],
                "openings_mm": {
                    name: list(pair) for name, pair in world.openings().items()
                },
                "answer": EXPECTED[world.name],
            }
            for world in WORLDS
        },
    }


def view(view_id: int) -> View:
    role = view_id % 10
    x, y = FILMS[role]
    mid_x, mid_y = (sum(span) / 2000 for span in (x, y))
    names = {1: "Left overlap", 2: "Right overlap", 3: "Guide and bare grooves"}
    if role == 3:
        eye, aim = (mid_x, mid_y, 3.5), (mid_x, mid_y, 0)
    else:
        eye, aim = (mid_x, -3, mid_y), (mid_x, 0, mid_y)
    suffix = "" if view_id in SOURCE else f" · completion {view_id // 10}"
    return View(view_id, names[role] + suffix, eye, aim, 45)
