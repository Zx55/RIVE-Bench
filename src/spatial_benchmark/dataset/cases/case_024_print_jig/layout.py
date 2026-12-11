"""Shared geometry for the geared proof-press fixture."""

from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

QUERY = "print_registration_jig"
SOURCE = (1, 2, 3, 4)
PRIVATE = tuple(state * 10 + role for state in range(1, 5) for role in SOURCE)
OPTIONS = {letter: f"Pad {letter}" for letter in "ABCD"}
QUESTION = (
    "Rotate the crank along its slot to the other stop, a quarter-turn away. The "
    "end brass gears are fixed to the crank and stamp shafts; the intermediate "
    "gears spin on separate axles. The photos are overhead. Before turning the crank, "
    "reinstall the stamp arm at the starting angle shown in Image 3. "
    "The large brass bolt and steel screw belong to "
    "the same fixed frame in Images 3 and 4. "
    "After turning the crank, lower the round stamp "
    "face vertically. Which pad contains the entire face? Choose one."
)

INPUT_X = 720
MODULE = 10
SLOT_RADIUS = 106
SLOT_HALF_WIDTH = 13
PIN_RADIUS = 8
FACE_RADIUS = 27
ANCHORS = ((-410, 338), (382, -308))
ARM_Z = 238
FACE_BOTTOM = 181
PAD_TOP = 128
BOLT_TOP = 141
GEAR_TOP = 87
PRESS_UNDERSIDE = 93
CRANK_OFFSET = 84
CAMERA_HEIGHT = 2700
CAMERA_WINDOW = {
    1: ((823, 4), 412, (1236, 924)),
    2: ((360, -4), 1120, (1400, 1050)),
    3: ((26, -3), 1152, (1440, 1080)),
    4: ((-14, -4), 1120, (1400, 1050)),
}

Point = tuple[int, int]


@dataclass(frozen=True)
class Pad:
    label: str
    center: Point
    half: Point

    def edges(self: Self) -> tuple[int, int, int, int]:
        x, y = self.center
        a, b = self.half
        return x - a, x + a, y - b, y + b


PADS = (
    Pad("A", (-242, 196), (125, 112)),
    Pad("B", (241, -196), (92, 103)),
    Pad("C", (255, 167), (95, 108)),
    Pad("D", (33, -305), (101, 106)),
)
MOVED_PADS = (
    PADS[0],
    replace(PADS[1], center=(276, 171)),
    replace(PADS[2], center=(241, -194)),
    PADS[3],
)


@dataclass(frozen=True)
class World:
    name: str
    slot_ccw: bool = True
    teeth: tuple[int, ...] = (24, 24, 24, 24)
    arm_mark: Point = (196, 242)
    arm_den: int = 1
    pads: tuple[Pad, ...] = PADS

    def initial_tip(self: Self) -> tuple[Fraction, Fraction]:
        x, y = self.arm_mark
        return Fraction(x, self.arm_den), Fraction(y, self.arm_den)

    def output_ccw(self: Self) -> bool:
        return self.slot_ccw == (len(self.teeth) % 2 == 1)

    def final_tip(self: Self) -> tuple[Fraction, Fraction]:
        x, y = self.initial_tip()
        return (-y, x) if self.output_ccw() else (y, -x)

    def gear_centers(self: Self) -> tuple[int, ...]:
        radii = [MODULE * teeth // 2 for teeth in self.teeth]
        centers = [0]
        for left, right in zip(radii[:-1], radii[1:], strict=True):
            centers.append(centers[-1] + left + right)
        return tuple(centers)

    def verdict(self: Self) -> dict[str, Fraction]:
        x, y = self.final_tip()
        margins = {}
        for pad in self.pads:
            left, right, low, high = pad.edges()
            edges = (x - left, right - x, y - low, high - y)
            margins[pad.label] = min(edges) - FACE_RADIUS
        return margins


BASE = World("base")
WORLDS = (
    BASE,
    replace(BASE, name="omit_1", slot_ccw=False),
    replace(BASE, name="omit_2", teeth=(24, 48, 24)),
    replace(BASE, name="omit_3", arm_mark=(9002, 724), arm_den=29),
    replace(BASE, name="omit_4", pads=MOVED_PADS),
)
EXPECTED = dict(zip((world.name for world in WORLDS), "BAADC", strict=True))


def validate_world(world: World) -> dict[str, str]:
    gear_x = world.gear_centers()
    assert world.teeth[0] == world.teeth[-1] == 24
    assert gear_x[0] == 0 and gear_x[-1] == INPUT_X
    for a, b, x, y in zip(
        world.teeth[:-1], world.teeth[1:], gear_x[:-1], gear_x[1:], strict=True
    ):
        assert (a + b) * MODULE == 2 * (y - x)
    assert SLOT_HALF_WIDTH > PIN_RADIUS
    assert FACE_BOTTOM > max(BOLT_TOP, PAD_TOP)
    assert GEAR_TOP < min(PRESS_UNDERSIDE, 8 + CRANK_OFFSET)
    x, y = world.initial_tip()
    assert x * x + y * y == sum(a * a for a in BASE.arm_mark)
    for pad in world.pads:
        left, right, low, high = pad.edges()
        assert -423 < left < right < 423 and -416 < low < high < 416
        for anchor_x, anchor_y in ANCHORS:
            dx = max(left - anchor_x, anchor_x - right, 0)
            dy = max(low - anchor_y, anchor_y - high, 0)
            assert dx * dx + dy * dy > 26**2
    for a, b in combinations(world.pads, 2):
        ax0, ax1, ay0, ay1 = a.edges()
        bx0, bx1, by0, by1 = b.edges()
        assert min(ax1, bx1) < max(ax0, bx0) or min(ay1, by1) < max(ay0, by0)
    margins = world.verdict()
    assert [name for name, gap in margins.items() if gap > 0] == [EXPECTED[world.name]]
    return {name: str(gap) for name, gap in margins.items()}


def geometry() -> Record:
    return {
        "drive_x_mm": INPUT_X,
        "gear_module_mm": MODULE,
        "gear_top_mm": GEAR_TOP,
        "under_press_bridge_mm": PRESS_UNDERSIDE,
        "under_crank_hood_mm": 8 + CRANK_OFFSET,
        "slot_radius_mm": SLOT_RADIUS,
        "slot_half_width_mm": SLOT_HALF_WIDTH,
        "pin_radius_mm": PIN_RADIUS,
        "fixed_marks_mm": [list(point) for point in ANCHORS],
        "face_radius_mm": FACE_RADIUS,
        "face_raised_z_mm": FACE_BOTTOM,
        "pad_top_z_mm": PAD_TOP,
        "bolt_top_z_mm": BOLT_TOP,
        "films": {
            str(i): [list(center), width, list(shape)]
            for i, (center, width, shape) in CAMERA_WINDOW.items()
        },
        "worlds": {
            world.name: {
                "slot_ccw": world.slot_ccw,
                "gears": list(world.teeth),
                "gear_centers_mm": list(world.gear_centers()),
                "initial_mark": list(world.arm_mark),
                "mark_divisor": world.arm_den,
                "pads_mm": {pad.label: list(pad.edges()) for pad in world.pads},
                "answer": EXPECTED[world.name],
            }
            for world in WORLDS
        },
    }


def role_world(variant: str, view_id: int) -> tuple[int, World]:
    role = view_id % 10
    index = view_id // 10 if view_id in PRIVATE else int(variant == "twin")
    return role, WORLDS[index]


def view(view_id: int) -> View:
    role = view_id % 10
    center, _, _ = CAMERA_WINDOW[role]
    x, y = (value / 1000 for value in center)
    names = {
        1: "Crank travel",
        2: "Drive train",
        3: "Raised stamp",
        4: "Fitted proof plate",
    }
    suffix = "" if view_id in SOURCE else f" · completion {view_id // 10}"
    return View(
        view_id, names[role] + suffix, (x, y, CAMERA_HEIGHT / 1000), (x, y, 0), 45
    )
