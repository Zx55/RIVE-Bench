"""Four landscaped paved lanes with forced flush or stepped transitions."""

from math import hypot

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

GRASS = (102, 144, 102)
PAVER = (196, 179, 154)
WATER = (78, 138, 160)
GOLD = (214, 172, 79)
LANES = {
    "A": (-4.5, 5.5, 0.26),
    "B": (-1.5, 7.7, 0.26),
    "C": (1.5, 6.6, 0.32),
    "D": (4.5, 8.8, 0.21),
}
TOP = 0.75
FIELDS = tuple("lip" + letter for letter in LANES)
BASE_WORLD = dict(zip(FIELDS, (1, 0, 1, 1), strict=True))
TWIN_WORLD = BASE_WORLD | {"lipB": 1, "lipD": 0}
CONTROLS = {
    "alternate_ramped_lane": (TWIN_WORLD, "D"),
    "missing_raised_landing": (BASE_WORLD | {"lipA": 0}, "AB"),
}


def answer(world: dict[str, int]) -> str:
    return "".join(letter for letter in LANES if world["lip" + letter] == 0)


def slope(scene: Space, y: float, lip: float, color: tuple[int, int, int]) -> None:
    entry, seam = -2.0, 3.40
    z_entry, z_seam = 0.055, TOP - lip
    length = hypot(seam - entry, z_seam - z_entry)
    half_normal_x = -0.9 * (z_seam - z_entry) / length
    half_normal_z = 0.9 * (seam - entry) / length
    scene.beam(
        (entry - half_normal_x, y, z_entry - half_normal_z),
        (seam - half_normal_x, y, z_seam - half_normal_z),
        1.8,
        color,
        "Continuous inclined paving slab",
    )


def draw(world: dict[str, int]) -> Space:
    scene = Space()
    scene.floor((1, 0), (28, 19), z=-0.07, color=GRASS)
    scene.floor((-4.27, 0), (4.55, 11.0), z=0.055, color=PAVER)
    for i in range(6):
        scene.box(
            (-5.74 + 0.19 * i, 0, 0.071),
            (0.11, 1.14, 0.023),
            GOLD,
            "Striped start mat weave",
        )
    for i, (letter, (y, end_x, step_height)) in enumerate(LANES.items()):
        lip = step_height * world["lip" + letter]
        color = PALETTE[i]
        slope(scene, y, lip, PAVER)
        scene.box(
            ((3.40 + end_x) / 2, y, (TOP - 0.1) / 2),
            (end_x - 3.4, 1.8, TOP + 0.1),
            PAVER,
            "Landing after forced threshold",
        )
        scene.box(
            (end_x - 0.43, y, TOP + 0.28),
            (0.81, 1.33, 0.42),
            TIMBER,
            "Bench seat and legs",
        )
        scene.box(
            (end_x - 0.08, y, TOP + 0.64), (0.18, 1.43, 0.64), TIMBER, "Bench back"
        )
        scene.label(letter, (end_x - 0.63, y, TOP + 0.524), 0.40, color=INK)
        # Different sides of the narrow seam register to the same width and datum.
        scene.mark(
            letter + "approach", (3.348, y - 0.28, TOP - lip - 0.006), color, 0.105
        )
        scene.mark(letter + "landing", (3.455, y + 0.27, TOP + 0.018), color, 0.105)
        if i < 3:
            scene.box(
                (2.95, y + 1.5, 0.30),
                (10.0, 0.79, 0.61),
                BASE,
                "Continuous raised planter divider",
            )
            for j in range(6):
                scene.cylinder(
                    (-1.2 + 1.40 * j, y + 1.5, 0.69),
                    0.27,
                    0.44,
                    GRASS,
                    "Planting along isolated lane",
                )
        scene.clutter(
            (end_x + 0.59, y - 0.27, 0.37), color=TIMBER, size=(0.64, 0.36, 0.68)
        )
    scene.floor((-0.1, 8), (6.8, 2.8), z=0.01, color=WATER)
    for i in range(9):
        scene.box(
            (-1.9 + i * 0.44, 8, 0.23),
            (0.37, 1.42, 0.16),
            TIMBER,
            "Unconnected timber garden bridge deck",
        )
    for y in (-5.72, 5.72):
        scene.box((3.85, y, 0.3), (11.7, 0.45, 0.60), BASE, "Paving boundary planter")
    scene.shot((1, 0, 29), (1, 0, 0), 19)
    scene.shot((3.8, 12.3, 4.2), (-0.1, 8, 0.23), 6.4)
    keys = tuple(letter + edge for letter in LANES for edge in ("approach", "landing"))
    scene.shot((-14, 0, 5.3), (3.4, 0, 0.36), 12.1, *keys, height_pixels=190)
    return scene


def decode(evidence: Record) -> dict[str, int]:
    image = evidence["3"]
    result = {}
    for letter in LANES:
        low, high = (point(image, letter + edge)[1] for edge in ("approach", "landing"))
        delta = low - high
        # The faces lie less than one centimetric pixel correction apart in projection.
        # Co-visible edges certify equality by continuity one slab reaches the other.
        if delta - 6 <= 14 <= delta + 6:
            raise ValueError(f"Lane {letter} has an unresolved step under pixel error.")
        result["lip" + letter] = int(delta > 14)
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
