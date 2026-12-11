"""A round hatch and the same two shafts through both studio levels."""

from itertools import product
from math import pi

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

BRICK = (154, 76, 62)
PIPE = (57, 146, 150)
WALL = (205, 198, 176)
SILVER = (180, 189, 193)
MATS = {"A": (-2, -1), "B": (2, -1), "C": (2, 1), "D": (-2, 1)}
SHAFTS = {"chimney": (-3.05, -2.2), "vent": (3.05, 2.2)}
FIELDS = ("hx", "hy", *(letter + axis for letter in MATS for axis in "xy"))
BASE_WORLD = {"hx": -2, "hy": -1} | {
    letter + axis: value
    for letter, center in MATS.items()
    for axis, value in zip("xy", center, strict=True)
}
TWIN_WORLD = BASE_WORLD | {"hx": 2, "hy": 1}
CONTROLS = {
    "unregistered_upper": (TWIN_WORLD, "C"),
    "hatch_over_other_mat": (BASE_WORLD | {"hx": 2}, "B"),
}


def answer(world: dict[str, int]) -> str:
    return "".join(
        letter
        for letter in MATS
        if (world["hx"], world["hy"]) == (world[letter + "x"], world[letter + "y"])
    )


def draw(world: dict[str, int]) -> Space:
    scene = Space()
    for level, prefix in ((0.0, "ground"), (3.4, "upper")):
        scene.floor((0, 0), (8, 6), z=level, color=STONE)
        for x in (-4, 4):
            scene.box((x, 0, level + 0.3), (0.14, 6, 0.6), WALL, "Studio side wall")
        scene.box((0, -3, level + 0.3), (8, 0.14, 0.6), WALL, "Studio back wall")
        for shaft_id, (x, y) in SHAFTS.items():
            color = BRICK if shaft_id == "chimney" else PIPE
            scene.box(
                (x + 0.68, y, level + 0.07),
                (0.31, 0.40, 0.14),
                color,
                "Shaft inspection collar",
            )
            scene.mark(prefix + shaft_id, (x + 0.68, y, level + 0.147), color, 0.12)
        for x in (-1.65, -0.65, 0.35, 1.35):
            scene.clutter((x, 2.56, level + 0.28), color=TIMBER, size=(0.55, 0.4, 0.50))
    cx, cy = SHAFTS["chimney"]
    scene.box((cx, cy, 1.99), (0.79, 0.62, 4.02), BRICK, "Continuous chimney stack")
    for z in (0.24, 0.6, 0.96, 1.32, 1.68, 2.04, 2.4, 2.76, 3.12, 3.48, 3.84):
        scene.box((cx, cy, z), (0.802, 0.631, 0.024), SILVER, "Chimney mortar course")
    vx, vy = SHAFTS["vent"]
    scene.cylinder(
        (vx, vy, 2.03), 0.335, 4.07, PIPE, "Continuous vent pipe through slab"
    )
    for z in (0.19, 1.57, 2.84, 3.64):
        scene.cylinder((vx, vy, z), 0.365, 0.11, SILVER, "Pipe collar")
    scene.box(
        (cx, cy, 2.23),
        (1.04, 0.85, 0.15),
        BRICK,
        "Widened chimney collar below the upper slab",
    )
    scene.cylinder(
        (vx, vy, 2.23), 0.47, 0.17, PIPE, "Widened vent collar below the upper slab"
    )
    for i, label in enumerate(MATS):
        x, y = world[label + "x"], world[label + "y"]
        scene.box((x, y, 0.025), (1.48, 1.42, 0.049), PALETTE[i], "Marked studio mat")
        scene.mark("mat" + label, (x, y, 0.061), PALETTE[i], 0.14)
        scene.label(label, (x, y + 0.28, 0.054), 0.32, color=INK)
    hx, hy = world["hx"], world["hy"]
    scene.cylinder((hx, hy, 3.445), 0.65, 0.088, BASE, "Round fitted ceiling hatch rim")
    scene.cylinder((hx, hy, 3.500), 0.52, 0.045, INK, "Flush round hatch cover")
    scene.mark("hatch", (hx, hy, 3.531), PALETTE[6], 0.14)
    scene.box((-3.63, 0.55, 0.35), (0.49, 1.8, 0.70), TIMBER, "Potting cabinet")
    scene.floor((6.5, 0), (3.0, 3.0), z=0, color=STONE)
    scene.cylinder((6.5, 0, 0.045), 0.54, 0.09, SILVER, "Portable fan base")
    scene.cylinder((6.5, 0, 0.41), 0.10, 0.74, PIPE, "Portable fan pole")
    scene.cylinder((6.5, 0, 0.86), 0.42, 0.19, PIPE, "Portable fan head")
    for j in range(3):
        scene.box(
            (6.5, -0.24 + 0.24 * j, 0.96), (0.49, 0.035, 0.03), INK, "Fan grating"
        )
    ground = ("groundchimney", "groundvent", *("mat" + letter for letter in MATS))
    scene.lamp((0, 0, 2.80), (0, 0, 0), 390, 4.5)
    scene.lamp((-3, 1.5, 2.75), (-2, 0, 0), 150, 2)
    scene.shot((0, 0, 2.93), (0, 0, 0), 9.35, *ground)
    scene.shot((9.3, -4.4, 3.2), (6.5, 0, 0.42), 3.4)
    scene.shot(
        (0, 0, 20), (0, 0, 3.4), 9.35, "upperchimney", "uppervent", "hatch", yaw=pi
    )
    return scene


def calibrated_coordinate(p: float, a: float, b: float, axis: int) -> int:
    start = SHAFTS["chimney"][axis] + (0.68 if axis == 0 else 0.0)
    end = SHAFTS["vent"][axis] + (0.68 if axis == 0 else 0.0)
    if abs(b - a) <= 6:
        raise ValueError("The two shaft datums must be independently visible.")
    measurements = [
        start + (p + dp - a - da) * (end - start) / (b + db - a - da)
        for dp, da, db in product((-3, 3), repeat=3)
    ]
    center = round((min(measurements) + max(measurements)) / 2)
    if max(abs(value - center) for value in measurements) >= 0.15:
        raise ValueError("The RGB registration does not resolve a unique floor bin.")
    return center


def decode(evidence: Record) -> dict[str, int]:
    result = {}
    pictures = (
        ("1", "ground", {letter: "mat" + letter for letter in MATS}),
        ("3", "upper", {"h": "hatch"}),
    )
    for view_id, prefix, keys in pictures:
        image = evidence[view_id]
        a, b = (point(image, prefix + shaft) for shaft in SHAFTS)
        for field, key in keys.items():
            p = point(image, key)
            for axis, letter in enumerate("xy"):
                result[field + letter] = calibrated_coordinate(
                    p[axis], a[axis], b[axis], axis
                )
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
