"""A fitted garden manifold selects one of two physically separate basins."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

BRICK = (166, 81, 63)
BLUE = (52, 144, 157)
WATER = (57, 119, 142)
BRASS = (215, 168, 69)
GREEN = (92, 126, 90)
LEVEL = 2.2
PADS = {"A": (-4.78, 1.0), "B": (-2.35, 3.0), "C": (2.35, 0.2), "D": (4.78, 2.9)}
FIELDS = ("feed", *("low" + letter for letter in PADS))
BASE_WORLD = {"feed": -1} | {
    "low" + letter: int(z < LEVEL) for letter, (_, z) in PADS.items()
}
TWIN_WORLD = BASE_WORLD | {"feed": 1}
CONTROLS = {
    "opposite_live_elbow": (TWIN_WORLD, "C"),
    "lowered_west_surface": (BASE_WORLD | {"lowA": 0}, ""),
}


def answer(world: dict[str, int]) -> str:
    return "".join(
        letter
        for letter, (x, _) in PADS.items()
        if (-1 if x < 0 else 1) == world["feed"] and world["low" + letter]
    )


def surround(
    scene: Space,
    x: float,
    y: float,
    width: float,
    depth: float,
    base: float,
    crest: float,
    color: tuple[int, int, int],
) -> None:
    for side in (-1, 1):
        scene.box(
            (x + side * width / 2, y, (base + crest) / 2),
            (0.19, depth + 0.2, crest - base),
            color,
            "Watertight sidewall",
        )
        scene.box(
            (x, y + side * depth / 2, (base + crest) / 2),
            (width, 0.19, crest - base),
            color,
            "Watertight endwall",
        )


def draw(world: dict[str, int]) -> Space:
    scene = Space()
    scene.floor((0, 0), (20, 17), z=-0.04, color=GREEN)
    scene.floor((0, -4.5), (2.9, 2.2), z=0.05)
    surround(scene, 0, -4.5, 2.9, 2.2, 0.05, 2.73, STONE)
    scene.box(
        (0, -4.5, 0.5 * LEVEL), (2.69, 2.00, LEVEL), WATER, "Held stilling-well surface"
    )
    scene.cylinder((-0.42, -4.73, LEVEL + 0.019), 0.20, 0.08, BRASS, "Surface float")
    scene.mark("float", (-0.42, -4.73, LEVEL + 0.072), BRASS, 0.14)
    scene.beam(
        (0.63, -4.95, 0.03), (0.63, -4.95, 2.80), 0.08, INK, "Well elevation staff"
    )
    scene.box(
        (0.63, -4.95, LEVEL), (0.29, 0.16, 0.12), BRASS, "Visible level datum band"
    )
    scene.beam((0, -3.35, 0.35), (0, -2.55, 0.35), 0.32, BASE, "Common low well outlet")
    scene.cylinder(
        (0, -3.07, 0.57), 0.26, 0.10, INK, "Closed master valve prior to the test"
    )
    scene.box((0, -3.07, 0.68), (0.54, 0.12, 0.12), BRICK, "Master valve handle")
    scene.beam(
        (0.75, -4.95, LEVEL),
        (1.05, -4.95, LEVEL),
        0.065,
        BRASS,
        "Tie from the well staff to the level transfer rail",
    )
    scene.beam(
        (1.05, -4.95, LEVEL),
        (1.05, 2.02, LEVEL),
        0.065,
        BRASS,
        "Continuous level transfer rail",
    )
    scene.beam(
        (-1.03, 2.02, LEVEL),
        (1.05, 2.02, LEVEL),
        0.065,
        BRASS,
        "Tie across the two basin staffs",
    )
    for side in (-1, 1):
        x = side * 3.48
        tint = BLUE if side < 0 else BRICK
        scene.floor((x, 1.58), (4.6, 5.5), z=0.02)
        surround(scene, x, 1.58, 4.6, 5.5, 0.02, 2.73, STONE)
        scene.beam(
            (x, -2.67, 0.35),
            (x, -1.10, 0.35),
            0.31,
            tint,
            "Receiving low pipe through front wall",
        )
        scene.beam(
            (x, -1.12, 0.35),
            (x, -0.75, 0.35),
            0.31,
            tint,
            "Open receiving end inside dry basin",
        )
        scene.cylinder((x, -2.64, 0.495), 0.23, 0.14, tint, "Port coupling collar")
        scene.mark("west" if side < 0 else "east", (x, -2.01, 0.516), tint, 0.14)
        if side == world["feed"]:
            scene.beam(
                (0, -2.56, 0.35),
                (x, -2.56, 0.35),
                0.32,
                tint,
                "Fitted communicating elbow",
            )
            scene.cylinder(
                (x, -2.99, 0.83), 0.19, 0.18, BRASS, "Installed cleanout on live elbow"
            )
            scene.mark("live", (x, -2.99, 0.944), BRASS, 0.14)
        else:
            scene.box(
                (x, -2.94, 0.32),
                (0.54, 0.34, 0.64),
                INK,
                "Sealed cap on unused receiving port",
            )
        scene.clutter((x, 3.72, 0.24), color=TIMBER, size=(0.65, 0.36, 0.42))
    for i, (letter, (x, z)) in enumerate(PADS.items()):
        scene.box(
            (x, 2.02, z / 2), (0.96, 1.1, z), PALETTE[i], "Dry raised stepping pad"
        )
        scene.mark(letter, (x, 2.02, z + 0.014), PALETTE[i], 0.15)
        scene.label(letter, (x, 2.36, z + 0.008), 0.35, color=INK)
    for x in (-1.03, 1.03):
        scene.beam((x, 2.02, 0.04), (x, 2.02, 3.55), 0.09, BASE, "Basin level staff")
        scene.box(
            (x, 2.02, LEVEL - 0.046),
            (0.3, 0.3, 0.10),
            BRASS,
            "Common level datum summit",
        )
        scene.mark(
            "datum" if x < 0 else "datum_other",
            (x * 0.72, 2.02, LEVEL + 0.059),
            BRASS,
            0.12,
        )
    scene.floor((7.83, -4.1), (3.45, 2.9), z=0.05)
    scene.box((7.83, -4.1, 0.43), (2.15, 1.15, 0.70), TIMBER, "Storage bench")
    scene.beam(
        (7.18, -4.31, 0.95), (8.48, -4.31, 0.95), 0.24, BLUE, "Unfitted spare elbow"
    )
    scene.beam(
        (8.48, -4.31, 0.95),
        (8.48, -3.74, 0.95),
        0.24,
        BLUE,
        "Unfitted spare elbow bend",
    )
    scene.shot((0, -13.68, 12), (0, -4.05, 1.17), 11.3, "float", "west", "east", "live")
    scene.shot((0, -6.65, 19.1), (0, 2.68, 1.2), 13, *PADS, "datum", "datum_other")
    scene.shot((9.76, -7.39, 4.72), (7.83, -4.1, 0.65), 3.8)
    return scene


def decode(evidence: Record) -> dict[str, int]:
    first, second = evidence["1"], evidence["2"]
    west, east, live = (point(first, name)[0] for name in ("west", "east", "live"))
    if abs(west - east) <= 20 or min(abs(live - west), abs(live - east)) >= 12:
        raise ValueError("The installed connector lacks a registered receiving port.")
    result = {"feed": -1 if abs(live - west) < abs(live - east) else 1}
    datum = point(second, "datum")[1]
    if abs(datum - point(second, "datum_other")[1]) > 3:
        raise ValueError("The two basin staffs must show the same level.")
    for letter in PADS:
        margin = point(second, letter)[1] - datum
        if abs(margin) <= 6:
            raise ValueError(
                f"Pad {letter} is not separated from the waterline under pixel error."
            )
        result["low" + letter] = int(margin > 0)
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
