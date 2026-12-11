"""Shared millimetre model for the plinth service-rack prototype."""

from dataclasses import dataclass, replace
from itertools import permutations
from typing import Self, TypeAlias

Point: TypeAlias = tuple[int, int]
PinPair: TypeAlias = tuple[Point, Point]

CHOICES = ("A", "B", "C", "D")
BADGES = ("circle", "square", "diamond", "triangle")
SHOES_X = (-1155, -385, 385, 1155)
PEDESTALS_X = (-770, 770)
SOCKETS: tuple[PinPair, ...] = (
    ((-160, 15), (80, 75)),
    ((-67, -88), (146, 49)),
    ((-138, 71), (144, -66)),
    ((-164, -74), (-59, 89)),
)
LOCATOR_MARKS = ((-213, -177), (213, -177))
PLATE_SIZE = (520, 428)
TRAY_UNDERSIDE = 1710
TOP_OPEN = 1540
LOWER_UNDERSIDE = 621
LOWER_OPEN = 457
PIN_RADIUS = 13
SOCKET_RADIUS = 73


@dataclass(frozen=True)
class World:
    top: tuple[int, int]
    lower: tuple[int, int, int, int]
    shoes: tuple[int, int, int, int]
    gauges: tuple[int, int, int, int]

    def contacted_shoe(self: Self) -> int:
        (upper,) = (
            index for index, height in enumerate(self.top) if height == TRAY_UNDERSIDE
        )
        (reached,) = (
            index
            for index in range(upper * 2, upper * 2 + 2)
            if self.lower[index] == LOWER_UNDERSIDE
        )
        return reached

    def verdicts(self: Self) -> tuple[bool, ...]:
        sockets = SOCKETS[self.shoes[self.contacted_shoe()]]
        return tuple(fits(SOCKETS[pattern], sockets) for pattern in self.gauges)

    def answers(self: Self) -> tuple[str, ...]:
        return tuple(
            letter
            for letter, answer in zip(CHOICES, self.verdicts(), strict=True)
            if answer
        )


BASE = World(
    (TRAY_UNDERSIDE, TOP_OPEN),
    (LOWER_UNDERSIDE, LOWER_OPEN, LOWER_UNDERSIDE, LOWER_OPEN),
    (2, 0, 3, 1),
    (0, 1, 2, 3),
)
WORLDS = {
    "base": BASE,
    "omit-1": replace(BASE, top=(TOP_OPEN, TRAY_UNDERSIDE)),
    "omit-2": replace(
        BASE, lower=(LOWER_OPEN, LOWER_UNDERSIDE, LOWER_UNDERSIDE, LOWER_OPEN)
    ),
    "omit-3": replace(BASE, shoes=(1, 0, 3, 1)),
    "omit-4": replace(BASE, gauges=(0, 2, 1, 3)),
}


def squared_distance(a: Point, b: Point) -> int:
    return sum((u - v) ** 2 for u, v in zip(a, b, strict=True))


def fits(pins: PinPair, sockets: PinPair) -> bool:
    return any(
        all(
            squared_distance(pin, opening) <= (SOCKET_RADIUS - PIN_RADIUS) ** 2
            for pin, opening in zip(pins, pairing, strict=True)
        )
        for pairing in permutations(sockets)
    )
