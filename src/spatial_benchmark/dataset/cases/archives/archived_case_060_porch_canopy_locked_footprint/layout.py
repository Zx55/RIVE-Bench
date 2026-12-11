"""A two-position fitted canopy and four finite mats on one registered porch."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "porch_canopy_locked_footprint"
SIDES = ("left", "right", "near", "far")
NAMES = ("roof", "A", "B", "C", "D")
FIELDS = tuple(f"{name}_{side}" for name, side in product(NAMES, SIDES))
MARGINS = tuple(f"guard_{c}" for c in "abcd")
AXES = ((0, -3160, 6320, "x"), (1, -1790, 3580, "y"))
COLOURED_POSTS = (PALETTE[0], PALETTE[3], PALETTE[4], PALETTE[7])
CORNERS = ((-3.16, -1.79), (3.16, -1.79), (-3.16, 1.79), (3.16, 1.79))
CANVAS = (198, 200, 183)
RUST = (158, 89, 61)
GOLD = (228, 169, 44)
DARK = (60, 78, 82)
ROOF_Z = 2.96
MARK_INSET = 65
UPPER_FIXTURE_PREFIX = "Canopy hardware"


def box_bounds(x: int, y: int, dx: int, dy: int) -> tuple[int, ...]:
    return x - dx, x + dx, y - dy, y + dy


MATS = {
    name: box_bounds(x, y, 380, 340)
    for name, (x, y) in zip(
        "ABCD", ((-1220, 0), (1260, 0), (1550, 1050), (-1300, -1250)), strict=True
    )
}


def state(x: int) -> dict[str, int]:
    bounds = {"roof": box_bounds(x, 150, 1400, 950), **MATS}
    return {
        f"{name}_{side}": value
        for name, values in bounds.items()
        for side, value in zip(SIDES, values, strict=True)
    }


BASE_WORLD = state(1200)
TWIN_WORLD = state(-1200)
MATS_SWAPPED = BASE_WORLD | {
    f"{letter}_{side}": BASE_WORLD[f"{other}_{side}"]
    for letter, other in (("B", "C"), ("C", "B"))
    for side in SIDES
}
CONTROLS = {"west": (TWIN_WORLD, "A"), "mats_swapped": (MATS_SWAPPED, "C")}


def clearance(world: dict[str, int], option: str) -> int:
    return min(
        (world[f"{option}_{side}"] - world[f"roof_{side}"])
        * (1 if side in ("left", "near") else -1)
        for side in SIDES
    )


def answer(world: dict[str, int]) -> str:
    return "".join(option for option in "ABCD" if clearance(world, option) > 0)


def limits(world: dict[str, int], name: str) -> tuple[float, ...]:
    return tuple(world[f"{name}_{side}"] / 1000 for side in SIDES)


def surface_marks(
    scene: Space,
    name: str,
    bounds: tuple[float, ...],
    z: float,
    color: tuple[int, int, int],
) -> tuple[str, str]:
    a, b, c, d = bounds
    p = MARK_INSET / 1000
    keys = (name + "lower", name + "upper")
    for key, x, y in ((keys[0], a + p, c + p), (keys[1], b - p, d - p)):
        scene.mark(key, (x, y, z), color, 0.043)
    return keys


def columns(scene: Space) -> tuple[tuple[str, ...], tuple[str, ...]]:
    below, above = [], []
    for i, ((x, y), swatch) in enumerate(zip(CORNERS, COLOURED_POSTS, strict=True)):
        scene.box((x, y, 1.49), (0.17, 0.17, 2.98), swatch, "Fixed porch column")
        # Both horizontal datum plates have the same centerline as their post.
        scene.box((x, y, 1.35), (0.31, 0.31, 0.16), swatch, "Lower datum collar")
        scene.box(
            (x, y, 2.69),
            (0.31, 0.31, 0.15),
            swatch,
            f"{UPPER_FIXTURE_PREFIX} upper datum collar",
        )
        # The elevated camera looks up; the other camera looks down from the same level.
        for prefix, z, keys in (("g", 1.438, below), ("h", 2.603, above)):
            key = f"{prefix}{i}"
            scene.mark(key, (x, y, z), swatch, 0.063)
            keys.append(key)
    return tuple(below), tuple(above)


def add_canopy(
    scene: Space, world: dict[str, int], upper: tuple[str, ...]
) -> tuple[str, ...]:
    a, b, c, d = bounds = limits(world, "roof")
    x = (a + b) / 2
    y = (c + d) / 2
    scene.box(
        (x, y, ROOF_Z + 0.083),
        (b - a, d - c, 0.166),
        CANVAS,
        f"{UPPER_FIXTURE_PREFIX} solid roof leaf",
    )
    for v in (c + 0.025, d - 0.025):
        scene.box(
            (x, v, ROOF_Z + 0.014),
            (b - a, 0.050, 0.047),
            RUST,
            f"{UPPER_FIXTURE_PREFIX} roof seam",
        )
    for rail_y, root_y in ((-1.50, -1.79), (1.50, 1.79)):
        scene.box(
            (0, rail_y, 2.825),
            (6.42, 0.128, 0.14),
            BASE,
            f"{UPPER_FIXTURE_PREFIX} guide rail",
        )
        for u in (-3.16, 3.16):
            scene.box(
                (u, (rail_y + root_y) / 2, 2.825),
                (0.21, abs(rail_y - root_y) + 0.15, 0.092),
                TIMBER,
                f"{UPPER_FIXTURE_PREFIX} joist to fixed post",
            )
        v = c if rail_y < 0 else d
        for dx in (-0.88, 0.88):
            scene.box(
                (x + dx, (v + rail_y) / 2, 2.91),
                (0.079, abs(rail_y - v) + 0.10, 0.105),
                DARK,
                f"{UPPER_FIXTURE_PREFIX} attached sliding arm",
            )
            scene.box(
                (x + dx, rail_y, 2.765),
                (0.183, 0.204, 0.22),
                DARK,
                f"{UPPER_FIXTURE_PREFIX} bolted slider shoe",
            )
    for side, v in (("west", -1.2), ("east", 1.2)):
        scene.box(
            (v, -1.50, 2.738),
            (0.22, 0.27, 0.10),
            RUST,
            f"{UPPER_FIXTURE_PREFIX} {side} keyed socket",
        )
        scene.mark(f"{side}_seat", (v, -1.50, 2.675), DARK, 0.054)
    scene.box(
        (x, (c - 1.50) / 2, 2.81),
        (0.12, abs(c + 1.50) + 0.03, 0.075),
        GOLD,
        f"{UPPER_FIXTURE_PREFIX} latch arm fixed to the roof",
    )
    scene.box(
        (x, c + 0.042, 2.86),
        (0.17, 0.14, 0.225),
        GOLD,
        f"{UPPER_FIXTURE_PREFIX} fastening tongue through the canopy edge",
    )
    scene.cylinder(
        (x, -1.50, 2.675),
        0.087,
        0.218,
        GOLD,
        f"{UPPER_FIXTURE_PREFIX} fitted locking pin",
    )
    scene.mark("lock", (x, -1.50, 2.554), GOLD, 0.071)
    roof_marks = surface_marks(scene, "roof", bounds, ROOF_Z - 0.023, PALETTE[5])
    return (*upper, "lock", *roof_marks)


def paving(
    scene: Space, world: dict[str, int], ground: tuple[str, ...]
) -> tuple[str, ...]:
    scene.floor((0, 0), (7.18, 4.14), color=STONE)
    for x in range(-3, 4):
        scene.box((x, 0, 0.004), (0.015, 4.0, 0.008), TIMBER, "Paving joint")
    for y in range(-2, 3):
        scene.box((0, y, 0.005), (7.0, 0.015, 0.009), TIMBER, "Paving joint")
    mats = list(ground)
    for letter, color in zip(
        "ABCD", (PALETTE[4], PALETTE[0], PALETTE[2], PALETTE[3]), strict=True
    ):
        a, b, c, d = bounds = limits(world, letter)
        x, y = (a + b) / 2, (c + d) / 2
        scene.box((x, y, 0.027), (b - a, d - c, 0.054), color, "Full marked mat")
        scene.box((x, y, 0.059), (0.30, 0.25, 0.009), PALETTE[6], "Mat lettering patch")
        scene.label(letter, (x, y, 0.066), 0.208)
        mats += surface_marks(scene, letter, bounds, 0.066, PALETTE[6])
    scene.clutter((0, 1.58, 0.15), size=(0.54, 0.31, 0.30))
    return tuple(mats)


def detached_bench(scene: Space) -> None:
    scene.floor((25, 0), (6.2, 4.3), color=STONE)
    scene.box(
        (25.1, 0.20, 0.54), (2.71, 0.70, 0.13), TIMBER, "Detached porch bench seat"
    )
    scene.box((25.1, 0.55, 0.93), (2.71, 0.13, 0.58), TIMBER, "Bench back")
    for x in (24.1, 26.1):
        scene.box((x, 0.21, 0.26), (0.15, 0.55, 0.52), DARK, "Bench legs")
    for i in range(4):
        scene.box(
            (25.51 - 0.024 * i, 0.15 + 0.018 * i, 0.65 + 0.05 * i),
            (0.75, 0.40, 0.085),
            CANVAS,
            "Folded spare weather fabric",
        )
    scene.clutter((23.9, 0.8, 0.31), size=(0.57, 0.50, 0.62))
    for x in (23.6, 26.9):
        scene.cylinder((x, 0.38, 0.19), 0.185, 0.38, RUST, "Potted herb sleeve")
        for dx in (-0.08, 0.05, 0.12):
            scene.beam(
                (x, 0.40, 0.35), (x + dx, 0.36, 0.64), 0.030, PALETTE[2], "Herb stalk"
            )


def draw(world: dict[str, int]) -> Space:
    scene = Space(lighting=(1.15, 260))
    lower, upper = columns(scene)
    high = add_canopy(scene, world, upper)
    low = paving(scene, world, lower)
    detached_bench(scene)
    scene.shot((0, 0, 1.9), (0, 0, 3.1), 7.42, *high, height_pixels=945)
    scene.shot((27.9, -3.9, 2.95), (25.0, 0.21, 0.61), 4.53, height_pixels=790)
    scene.shot((0, 0, 1.89), (0, 0, 0), 7.42, *low, height_pixels=945)
    return scene


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
