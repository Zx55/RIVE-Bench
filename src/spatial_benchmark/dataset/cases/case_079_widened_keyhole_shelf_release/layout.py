"""Visible paired keyholes, fixed retained screws, and a common sideways shift."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "widened_keyhole_shelf_release"
LETTERS = "ABCD"
OPTIONS = dict(zip(LETTERS, ("Cedar", "Birch", "Ash", "Walnut"), strict=True))
SIDES = ("left", "right")
FIELDS = tuple(letter + side for letter, side in product(LETTERS, SIDES))
PLATE_Y = -0.033
PLATE_SIZE = (0.84, 0.012, 0.218)
SCREWS = (-0.79, 0.79)
LEVELS = (2.18, 1.67, 1.16, 0.65)
WALL_STOPS = 360
NECK = 14
HEAD = 23
HOLE = 65
SHANK = 8
SHANK_CERT = 9
INNER = 33
OUTER = 63
SLIDE_HOLE_CERT = 52
TAIL = 27
RIM_INSET = 6
HOLE_OUTSET = 9
NECK_OUTSET = 7
RULER_WIDTH = 936
RULER_HEIGHT = 1970
WOOD = ((188, 130, 89), (173, 137, 89), (176, 159, 110), (132, 92, 68))
PLATE = (117, 133, 137)
MANTLE = (85, 98, 90)
HEAD_COLOR = (189, 181, 151)
PLASTER = (185, 181, 155)
DARK = (56, 57, 52)
TAN = (236, 219, 184)
RIM = PALETTE[5]
CIRCLE = PALETTE[0]
NECK_COLOR = PALETTE[3]
DATUM = PALETTE[1]
BAND_NAMES = ("head", "hole", "neck")


def make_state(offsets: tuple[tuple[int, int], ...]) -> dict[str, int]:
    return dict(zip(FIELDS, (d for pair in offsets for d in pair), strict=True))


BASE = make_state(((96, 268), (130, 150), (106, -126), (282, 94)))
TWIN = make_state(((96, 268), (130, 319), (106, -126), (282, 276)))
LEFT_ALTERNATE = make_state(((260, 268), (317, 150), (106, -126), (282, 94)))


def offsets(state: dict[str, int], letter: str) -> tuple[int, int]:
    return state[letter + "left"], state[letter + "right"]


def answer(state: dict[str, int]) -> str:
    result = []
    for letter in LETTERS:
        left, right = offsets(state, letter)
        if max(-WALL_STOPS, left - INNER, right - INNER) <= min(
            WALL_STOPS, left + INNER, right + INNER
        ):
            result.append(letter)
        elif abs(left - right) <= 2 * OUTER:
            raise ValueError(f"The physical option {letter} needs a sharper witness.")
    return "".join(result)


def bracket_name(letter: str, side: str) -> str:
    return f"Open structural bracket {letter} {side}"


def cuts(state: dict[str, int]) -> list[Record]:
    return [
        {
            "part": bracket_name(letter, side),
            "screw_x": screw,
            "center_z": z - 0.177,
            "offset_mm": state[letter + side],
        }
        for (letter, z), (side, screw) in product(
            zip(LETTERS, LEVELS, strict=True), zip(SIDES, SCREWS, strict=True)
        )
    ]


def cylinder_front(
    scene: Space,
    point: tuple[float, float, float],
    r: float,
    h: float,
    color: tuple[int, int, int],
    name: str,
) -> None:
    scene.cylinder(point, r, h, color, name)
    scene.solids[-1]["face"] = "front"


def kit(scene: Space, z_top: float, name: str, color: tuple[int, int, int]) -> None:
    scene.box((0, -0.224, z_top - 0.034), (2.58, 0.447, 0.068), color, "Wood shelf")
    for i, x in enumerate((-0.91, 0.91)):
        scene.box(
            (x, -0.453, z_top - 0.032),
            (0.29, 0.015, 0.052),
            TAN,
            "Engraved floating shelf plaque",
        )
        scene.label(name.upper(), (x, -0.462, z_top - 0.032), 0.051, face="front")
        scene.cylinder(
            (x, -0.18, z_top + 0.034), 0.066, 0.068, PALETTE[2 * i], "Pottery cup"
        )


def bracket(scene: Space, row: Record) -> tuple[str, ...]:
    screw, z = row["screw_x"], row["center_z"]
    d = row["offset_mm"] / 1000
    hole = screw - d
    name = row["part"]
    label = "".join(part[0] for part in name.split()[-2:])
    scene.box((screw, PLATE_Y, z), PLATE_SIZE, PLATE, name)
    scene.box(
        (screw, -0.084, z + 0.107),
        (0.84, 0.114, 0.036),
        PLATE,
        "Welded bracket shoulder",
    )
    cylinder_front(
        scene,
        (screw, -0.037, z),
        SHANK / 1000,
        0.078,
        DARK,
        f"Anchored screw stem {label}",
    )
    cylinder_front(
        scene,
        (screw, -0.073, z),
        HEAD / 1000,
        0.019,
        HEAD_COLOR,
        f"Retaining head {label}",
    )
    for x in (screw - 0.386, screw + 0.386):
        for dz in (-0.082, 0.082):
            cylinder_front(
                scene,
                (x, -0.044, z + dz),
                0.009,
                0.013,
                DARK,
                "Permanent keyed plate rivet",
            )

    rel = (1 if d > 0 else -1) * (abs(d) + (HEAD - HOLE) / 1000) / 2
    at_neck = screw - rel
    groups = (
        ("head", screw, -0.098, (HEAD - RIM_INSET) / 1000, RIM, 0.0058),
        ("hole", hole, -0.046, (HOLE + HOLE_OUTSET) / 1000, CIRCLE, 0.007),
        ("neck", at_neck, -0.046, (NECK + NECK_OUTSET) / 1000, NECK_COLOR, 0.0055),
    )
    keys = []
    for marker, x, y, gap, color, radius in groups:
        for end, zz in (("minus", z - gap), ("plus", z + gap)):
            key = f"{label}_{marker}_{end}"
            scene.mark(key, (x, y, zz), color, radius, face="front")
            keys.append(key)
    return tuple(keys)


def scales(scene: Space, anchor: float, side: str) -> tuple[str, ...]:
    left = anchor - RULER_WIDTH / 2000
    right = anchor + RULER_WIDTH / 2000
    bottom, top = 0.32, 0.32 + RULER_HEIGHT / 1000
    y = -0.131
    scene.box(
        (anchor, y, bottom),
        (RULER_WIDTH / 1000, 0.022, 0.024),
        TAN,
        "Shared horizontal millimetre ruler",
    )
    scene.box(
        (left, y, (top + bottom) / 2),
        (0.025, 0.022, top - bottom),
        TAN,
        "Shared vertical millimetre ruler",
    )
    for i, x in enumerate((left, right)):
        scene.mark(f"{side}x{i}", (x, y - 0.025, bottom), DATUM, 0.015, face="front")
    for i, z in enumerate((bottom, top)):
        scene.mark(f"{side}z{i}", (left, y - 0.025, z), DATUM, 0.015, face="front")
    for i in range(1, 9):
        z = bottom + 0.2 * i
        scene.box(
            (left + 0.019, y - 0.014, z),
            (0.041, 0.012, 0.011),
            DARK,
            "Vertical ruler division",
        )
    return tuple(f"{side}{name}" for name in ("x0", "x1", "z0", "z1"))


def separate_spares(scene: Space) -> None:
    scene.floor((20, 0), (5, 3.5), color=PLASTER)
    scene.box((20.0, 0.1, 0.63), (1.85, 0.90, 0.17), WOOD[2], "Detached worktable")
    for x in (19.22, 20.78):
        scene.box((x, 0.13, 0.32), (0.15, 0.67, 0.64), MANTLE, "Workshop bench legs")
    scene.box(
        (20.0, 0.06, 0.752), (0.80, 0.33, 0.073), PLATE, "Unused replacement bracket"
    )
    scene.box(
        (19.98, 0.061, 0.795), (0.47, 0.073, 0.017), DARK, "Channel in detached fitting"
    )
    scene.cylinder((19.76, 0.06, 0.806), 0.073, 0.022, DARK, "Loose broad entry ring")
    scene.cylinder((20.50, -0.07, 0.745), 0.071, 0.055, HEAD_COLOR, "Loose fastener")
    scene.clutter((19.10, 0.92, 0.30), size=(0.34, 0.39, 0.60))


def draw(state: dict[str, int]) -> Space:
    scene = Space(lighting=(0.78, 480))
    scene.floor((0, -1.73), (4.2, 3.75), color=PLASTER)
    scene.box((0, 0.077, 1.32), (4.1, 0.155, 2.63), PLASTER, "Fixed workshop wall")
    boundary = 1.29 + WALL_STOPS / 1000
    for side in (-1, 1):
        scene.box(
            (side * (boundary + 0.06), -0.222, 1.30),
            (0.12, 0.48, 2.59),
            MANTLE,
            "Actual rail travel stop",
        )
    for z, name, color in zip(LEVELS, OPTIONS.values(), WOOD, strict=True):
        kit(scene, z, name, color)
    keys = {"left": [], "right": []}
    for part in cuts(state):
        side = part["part"].split()[-1]
        keys[side] += bracket(scene, part)
    separate_spares(scene)
    for side, anchor in zip(SIDES, SCREWS, strict=True):
        if side == "right":
            scene.shot((21.9, -3.5, 2.65), (20.0, 0.08, 0.61), 3.85, height_pixels=790)
        from_scale = scales(scene, anchor, side)
        scene.shot(
            (anchor * 1.06, -4, 1.28),
            (anchor * 1.06, 0, 1.28),
            2.43,
            *from_scale,
            *keys[side],
            height_pixels=2690,
        )
    return scene


def geometry() -> Record:
    result = make_layout(FIELDS, {"base": BASE, "twin": TWIN}, draw, answer)
    for variant in result["worlds"].values():
        variant["openings"] = cuts(variant["witness"])
    return result
