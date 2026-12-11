"""Oriented workshop cases and nested rectangular wall openings."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

WALL = (201, 191, 171)
BRICK = (166, 81, 63)
TEAL = (63, 115, 115)
THROAT = (112, 132, 134)
GOLD = (219, 175, 65)
STEEL = (154, 173, 177)
RUBBER = (58, 67, 71)
WHEELED = (112, 125, 119)
CASE_CENTRES = {"landscape": 20.25, "portrait": 23.75}
BODY = {"landscape": (1300, 650), "portrait": (650, 1300)}
THROATS = {"A": (1620, 1000), "B": (920, 1580), "C": (940, 980), "D": (1930, 380)}
MOUTH_EXTENSION = 180
FLOOR_Z = 0.04
DATUM_COLOURS = (PALETTE[5], PALETTE[6], PALETTE[0], PALETTE[3])
BODY_INSET = 0.09
JAMB_OFFSET = {"f": 0.073, "r": 0.035}
SILL_DATUM_OFFSET = 0.095
DEPTH = 0.34
FIELDS = (
    "case_width",
    "case_height",
    *(
        letter + face + axis
        for letter, face, axis in product(THROATS, ("f", "r"), ("w", "h"))
    ),
)
MARGINS = tuple(
    f"{letter.lower()}_{face}_{axis}"
    for letter, face, axis in product(THROATS, ("front", "rear"), ("width", "height"))
)
BASE_WORLD = {
    "case_width": BODY["landscape"][0],
    "case_height": BODY["landscape"][1],
} | {
    letter + face + axis: size + (MOUTH_EXTENSION if face == "f" else 0)
    for letter, sizes in THROATS.items()
    for face in ("f", "r")
    for axis, size in zip(("w", "h"), sizes, strict=True)
}
TWIN_WORLD = BASE_WORLD | {
    "case_width": BODY["portrait"][0],
    "case_height": BODY["portrait"][1],
}
CONTROLS = {
    "portrait_case": (TWIN_WORLD, "B"),
    "height_limit_D": (BASE_WORLD | {"Dfh": 730, "Drh": 730}, "AD"),
}


def margins(world: dict[str, int]) -> dict[str, int]:
    return {
        f"{letter.lower()}_{face_name}_{axis_name}": world[letter + face + axis]
        - world["case_" + axis_name]
        for letter, (face, face_name), (axis, axis_name) in product(
            THROATS,
            (("f", "front"), ("r", "rear")),
            (("w", "width"), ("h", "height")),
        )
    }


def answer(world: dict[str, int]) -> str:
    clearance = margins(world)
    return "".join(
        letter
        for letter in THROATS
        if all(
            clearance[key] > 0
            for key in MARGINS
            if key.startswith(letter.lower() + "_")
        )
    )


def register_scale(scene: Space, prefix: str, x: float, y: float) -> tuple[str, ...]:
    """Attach a pair of cross-graduations with real one-metre pitch."""
    for step in range(6):
        z = 0.10 + 0.25 * step
        scene.beam(
            (x, y, z), (x + 0.24, y, z), 0.030, GOLD, "Quarter-height graduation"
        )
    for step in range(5):
        px = x + 0.25 * step
        scene.beam(
            (px, y, 0.078), (px, y, 0.23), 0.030, GOLD, "Quarter-width graduation"
        )
    points = (
        (x, y - 0.018, 0.099),
        (x + 1, y - 0.018, 0.099),
        (x, y - 0.018, 0.349),
        (x, y - 0.018, 1.349),
    )
    tags = tuple(prefix + name for name in ("x0", "x1", "z0", "z1"))
    for name, point, color in zip(tags, points, DATUM_COLOURS, strict=True):
        scene.mark(name, point, color, 0.061, face="front")
    return tags


def shop_cases(scene: Space, active: str) -> tuple[str, ...]:
    scene.floor((22, 0), (9.2, 5.0), z=FLOOR_Z, color=STONE)
    scene.box(
        (22, 1.15, 1.47),
        (9.0, 0.21, 2.84),
        WALL,
        "Workshop wall behind the loading station",
    )
    for step in range(9):
        x = 18 + step
        scene.beam(
            (x, 1.036, FLOOR_Z),
            (x, 1.036, 2.75),
            0.014,
            STEEL,
            "Workshop square tile joint",
        )
    for step in range(1, 5):
        z = 0.5 * step
        scene.beam(
            (17.57, 1.036, z),
            (26.42, 1.036, z),
            0.014,
            STEEL,
            "Shared half-metre tile band",
        )

    marks = list(register_scale(scene, "kit", 17.71, -0.78))
    for name, x in CASE_CENTRES.items():
        w, h = (value / 1000 for value in BODY[name])
        foot = 0.75
        left, right = x - w / 2, x + w / 2
        scene.box((x, 0, foot + h / 2), (w, 0.44, h), TEAL, "Rigid tool case")
        for y in (-0.235, 0.235):
            scene.beam(
                (left + 0.03, y, foot + 0.52 * h),
                (right - 0.03, y, foot + 0.52 * h),
                0.038,
                BRICK,
                "Matching case latch belt",
            )
        marker_colour = GOLD if name == "landscape" else PALETTE[6]
        for corner, xx, zz in (
            ("ll", left + BODY_INSET, foot + BODY_INSET),
            ("ur", right - BODY_INSET, foot + h - BODY_INSET),
        ):
            key = name + corner
            scene.mark(key, (xx, -0.232, zz), marker_colour, 0.057, face="front")
            marks.append(key)

        if name == active:
            scene.box(
                (x, 0, 0.661), (1.61, 0.72, 0.174), WHEELED, "Wheeled carrier deck"
            )
            for dx in (-0.58, 0.58):
                for dy in (-0.30, 0.30):
                    scene.box(
                        (x + dx, dy, 0.43), (0.12, 0.10, 0.30), BASE, "Caster strut"
                    )
                    # A circular front-facing hub makes the wheels unmistakable in the fitted view.
                    scene.mark(
                        f"caster_{dx:g}_{dy:g}",
                        (x + dx, dy - 0.054, 0.258),
                        RUBBER,
                        0.183,
                        face="front",
                    )
                    scene.mark(
                        f"hub_{dx:g}_{dy:g}",
                        (x + dx, dy - 0.075, 0.258),
                        STEEL,
                        0.055,
                        face="front",
                    )
            scene.box(
                (x, -0.323, 0.78),
                (0.22, 0.16, 0.246),
                GOLD,
                "Clipped U-shaped retaining shoe on the wheeled carrier",
            )
            scene.mark("shoe", (x, -0.416, 0.788), PALETTE[1], 0.086, face="front")
            marks.append("shoe")
        else:
            scene.box(
                (x, 0, 0.66), (1.82, 0.92, 0.18), TIMBER, "Stationary storage bench"
            )
            for dx in (-0.76, 0.76):
                scene.box(
                    (x + dx, 0, 0.351),
                    (0.16, 0.86, 0.61),
                    TIMBER,
                    "Bench feet without wheels",
                )

    scene.clutter((25.9, 0.6, 0.35), size=(0.58, 0.49, 0.56))
    return tuple(marks)


def face(
    scene: Space,
    middle: float,
    y: float,
    depth: float,
    span: float,
    width: float,
    height: float,
    top: float,
    colour: tuple[int, int, int],
) -> None:
    for left, right in (
        (middle - span / 2, middle - width / 2),
        (middle + width / 2, middle + span / 2),
    ):
        scene.box(
            ((left + right) / 2, y + depth / 2, (top + FLOOR_Z) / 2),
            (right - left, depth, top - FLOOR_Z),
            colour,
            "Solid aim-side jamb",
        )
    underside = FLOOR_Z + height
    scene.box(
        (middle, y + depth / 2, (top + underside) / 2),
        (width, depth, top - underside),
        colour,
        "Solid head lintel",
    )


def openings(scene: Space, world: dict[str, int]) -> tuple[str, ...]:
    scene.floor((0, 0), (12.40, 4.2), z=FLOOR_Z, color=STONE)
    tags = list(register_scale(scene, "wall", -6.20, -0.41))
    scene.box(
        (5.93, -0.334, FLOOR_Z + 0.10), (0.21, 0.09, 0.20), BASE, "Sill datum bracket"
    )
    scene.mark(
        "sill_datum",
        (5.93, -0.39, FLOOR_Z + SILL_DATUM_OFFSET),
        PALETTE[1],
        0.067,
        face="front",
    )
    tags.append("sill_datum")
    for slot, (letter, x) in enumerate(
        zip(THROATS, (-4.11, -1.37, 1.37, 4.11), strict=True)
    ):
        opening_colour = PALETTE[slot]
        for prefix, y, depth, colour in (
            ("f", 0.18, DEPTH, WALL),
            ("r", 0.18 + DEPTH - 0.10, 0.10, THROAT),
        ):
            w, h = (world[letter + prefix + axis] / 1000 for axis in ("w", "h"))
            face(scene, x, y, depth, 2.74, w, h, 2.52, colour)
            offset = JAMB_OFFSET[prefix]
            radius = 0.049 if prefix == "f" else 0.034
            for name, xx, z, mark_colour in (
                ("l", x - w / 2 - offset, FLOOR_Z + 0.12, opening_colour),
                ("r", x + w / 2 + offset, FLOOR_Z + 0.12, opening_colour),
                ("t", x, FLOOR_Z + h + offset, opening_colour),
            ):
                key = letter + prefix + name
                scene.mark(key, (xx, y - 0.014, z), mark_colour, radius, face="front")
                tags.append(key)
        scene.box((x, 0.135, 2.24), (0.33, 0.082, 0.29), TIMBER, "Opening ID tile")
        scene.label(letter, (x, 0.083, 2.246), 0.25, face="front", color=INK)

    scene.box((-5.66, 0.29, 1.26), (0.35, 0.44, 2.44), WALL, "Left wall end pier")
    scene.box((5.66, 0.29, 1.26), (0.35, 0.44, 2.44), WALL, "Right wall end pier")
    return tuple(tags)


def draw(world: dict[str, int]) -> Space:
    scene = Space()
    active = "landscape" if world["case_width"] > world["case_height"] else "portrait"
    labels = shop_cases(scene, active)
    apertures = openings(scene, world)

    scene.floor((45, -1.5), (4.80, 3.8), z=FLOOR_Z, color=STONE)
    scene.box(
        (45, -1.5, 0.47), (2.7, 1.3, 0.78), TIMBER, "Unconnected spare-work shelf"
    )
    scene.box((44.65, -1.55, 0.89), (0.83, 0.50, 0.119), TEAL, "Unused spanner tray")
    for i in range(3):
        scene.beam(
            (44.43 + 0.19 * i, -1.70, 0.964),
            (44.69 + 0.19 * i, -1.37, 0.964),
            0.077,
            STEEL,
            "Separate maintenance tool",
        )
    scene.box(
        (45.58, -1.32, 0.90), (0.37, 0.22, 0.15), GOLD, "Loose tie-down latch spare"
    )

    scene.shot((22, -12, 1.35), (22, 0, 1.35), 9.20, *labels, height_pixels=637)
    scene.shot((47.8, -4.9, 4.1), (45, -1.5, 0.64), 4.30, height_pixels=780)
    scene.shot((0, -17, 1.27), (0, 0, 1.27), 12.60, *apertures, height_pixels=574)
    return scene


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
