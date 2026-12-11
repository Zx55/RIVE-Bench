"""Shared support geometry for the dish-carrier prototype, in meters."""

from dataclasses import dataclass, replace

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


@dataclass(frozen=True)
class Receiver:
    name: str
    x: float
    rim: float
    slots: tuple[float, float]


MATCHED = (-0.145, 0.055)
MIRRORED = (-0.055, 0.145)
BASE = (
    Receiver("Burgundy", -1.26, 0.700, MATCHED),
    Receiver("Olive", -0.42, 0.640, MIRRORED),
    Receiver("Blue", 0.42, 0.535, MIRRORED),
    Receiver("Slate", 1.26, 0.500, MATCHED),
)
LEDGE = 0.885
CARRIER_HEIGHT = 0.300
CARRIER_X = -2.16
PACKING_DECK = 0.600
FEET_LEN = 0.740
FEET_DEPTH = 0.040
FEET_HEIGHT = 0.042
SLOT_DEPTH = 0.086
WELL_DEPTH = 0.170
SIDE_INNER = 0.300
SIDE_OUTER = 0.397
BODY_WIDTH = 0.510

VIEWS = ("feet", "receivers", "height", "tall_rim", "oracle")
WORLDS = ("base", "without_feet", "without_receivers", "without_height")

CASE_ID = "cafe_dish_stack"
QUERY = "which_nested_carrier_exceeds_ledge"
TITLE = "Café dish-carrier stacks"
QUESTION = (
    "Center the red-grip carrier over one basket at a time with the grip facing away from the serving ledge, then lower it level. "
    "Which stack would rise above the ledge?"
)
OPTIONS = {
    "A": "Burgundy basket",
    "B": "Slate basket",
    "C": "Blue basket",
    "D": "Olive basket",
}
LABELS = {
    "base": "D",
    "without_feet": "A",
    "without_receivers": "A",
    "without_height": "C",
}
STATES = {"base": "base", "twin": "without_feet"}


def layout(world: str) -> tuple[tuple[Receiver, ...], tuple[float, float]]:
    burgundy, olive, blue, slate = BASE
    if world == "without_feet":
        return BASE, MIRRORED
    if world == "without_receivers":
        return (
            replace(burgundy, slots=MIRRORED),
            replace(olive, slots=MATCHED),
            blue,
            slate,
        ), MATCHED
    if world == "without_height":
        return (
            burgundy,
            replace(olive, rim=blue.rim),
            replace(blue, rim=olive.rim),
            slate,
        ), MATCHED
    return BASE, MATCHED


def geometry() -> Record:
    def millimeters(distance: float) -> int:
        return round(distance * 1000)

    worlds = {}
    for world in WORLDS:
        receivers, feet = layout(world)
        by_name = {item.name: item for item in receivers}
        placed = {}
        for letter, name in OPTIONS.items():
            item = by_name[name.removesuffix(" basket")]
            placed[letter] = {
                "x": millimeters(item.x),
                "near_slot": [
                    millimeters(item.slots[0] - SLOT_DEPTH / 2),
                    millimeters(item.slots[0] + SLOT_DEPTH / 2),
                ],
                "far_slot": [
                    millimeters(item.slots[1] - SLOT_DEPTH / 2),
                    millimeters(item.slots[1] + SLOT_DEPTH / 2),
                ],
                "rim": millimeters(item.rim),
                "floor": millimeters(item.rim - WELL_DEPTH),
            }
        worlds[world] = {
            "feet": [
                [millimeters(y - FEET_DEPTH / 2), millimeters(y + FEET_DEPTH / 2)]
                for y in feet
            ],
            "baskets": placed,
            "answer": LABELS[world],
        }
    return {
        "worlds": worlds,
        "carrier_height": millimeters(CARRIER_HEIGHT),
        "packing_deck": millimeters(PACKING_DECK),
        "ledge": millimeters(LEDGE),
        "rail_inner": millimeters(SIDE_INNER),
        "rail_outer": millimeters(SIDE_OUTER),
    }


def view(view_id: int, role: str) -> View:
    cameras = {
        "feet": ((CARRIER_X - 0.05, -0.02, 4.38), (CARRIER_X - 0.05, -0.02, 0.0), 45),
        "receivers": ((0.0, -0.01, 4.38), (0.0, -0.01, 0.0), 45),
        "height": ((-0.46, -5.43, 0.82), (-0.46, 0.0, 0.82), 45),
        "tall_rim": ((-1.26, -1.25, 0.60), (-1.26, 0.02, 0.68), 108),
        "oracle": ((-0.46, -5.43, 0.82), (-0.46, 0.0, 0.82), 45),
    }
    return View(view_id, role, *cameras[role], role)
