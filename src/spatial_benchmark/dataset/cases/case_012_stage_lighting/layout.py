"""Task and capture geometry in metres, without Blender dependencies."""

from dataclasses import dataclass
from pathlib import Path
from typing import Self

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point

LAYOUT = read_json(Path(__file__).with_name("layout.json"))
LETTERS = "ABCD"
SOURCE_IDS = range(1, 7)
VIEW_NAMES = (
    "Optical viewing hood",
    "Followspot receiver",
    "Lamp base plates",
    "Overhead mirror and sightline",
    "Northbound catch carts",
    "Eastbound catch carts",
)


@dataclass(frozen=True)
class Cart:
    label: str
    x: float
    y: float
    half_width: float
    north: bool
    color: tuple[int, int, int]

    def bounds(self: Self) -> tuple[float, float, float]:
        lateral, forward = (self.x, self.y) if self.north else (self.y, self.x)
        return lateral - self.half_width, lateral + self.half_width, forward - 0.40


def layout() -> Record:
    return read_json(Path(__file__).with_name("layout.json"))


def state(variant: str, omitted: int | None = None) -> Record:
    key = f"omit-{omitted}" if omitted else ("base" if variant == "base" else "omit-4")
    return LAYOUT["worlds"][key]


def carts(world: Record) -> list[Cart]:
    labels = list(LETTERS)
    if world["swap_south"]:
        labels[:2] = reversed(labels[:2])
    if world["swap_west"]:
        labels[2:] = reversed(labels[2:])
    colors = {cart["label"]: tuple(cart["color"]) for cart in LAYOUT["carts"]}
    return [
        Cart(
            letter,
            cart["x"],
            cart["y"],
            cart["half_width"],
            cart["north"],
            colors[letter],
        )
        for letter, cart in zip(labels, LAYOUT["carts"], strict=True)
    ]


def answer(world: Record) -> str:
    yes = []
    for cart in carts(world):
        lo, hi, rear = cart.bounds()
        x, y = world["disk_x"], world["disk_y"]
        lateral, forward = (x, y) if cart.north else (y, x)
        if lo < lateral < hi and rear < forward:
            yes.append(cart.label)

    return "".join(sorted(yes))


def camera(view: int, height: int = 700) -> tuple[Point, Point, float, tuple[int, int]]:
    spec = LAYOUT["cameras"][view - 1]
    width = round(height * spec["width"] / 700)
    focal = height / (2 * spec["half_height"])
    return (
        tuple(spec["location"]),
        tuple(spec["aim"]),
        36 * focal / width,
        (width, height),
    )
