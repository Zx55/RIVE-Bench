"""A real café carrier with upper slot pads and a second lower seating deck."""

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

CASE_ID = "cafe_carrier_two_support_levels"
LETTERS = "ABCD"
OPTIONS = dict(
    zip(
        LETTERS,
        ("Burgundy basket", "Slate basket", "Blue basket", "Olive basket"),
        strict=True,
    )
)
RACK_ORDER = "ADCB"
CENTERS = dict(zip(RACK_ORDER, (-1.12, -0.16, 0.80, 1.76), strict=True))
RIM_HEIGHTS = {"A": 780, "B": 460, "C": 480, "D": 720}
SLOT_X = (0.30, 0.41)
DEPTH = 280
LE = 900
PREP_X = -2.26
HEIGHT = 300
BODY_X_RADIUS = 255
RUNNER_X_RADIUS = 370
RUNNER_WIDTH = 40
RUNNER_INSET = 9
SLOT_OUTSET = 16
SLOT_HALF_WIDTH = 62.5
SLOT_RUN = 300
RUNNER_BOTTOM = 600
COVER = (211, 194, 145)
SLATE = (91, 104, 115)
SILVER = (170, 185, 179)
RED = (175, 67, 46)
DARK = (48, 63, 54)
MED = (108, 124, 113)
SKIN = {"A": (137, 52, 68), "B": SLATE, "C": (53, 107, 151), "D": (112, 125, 63)}
SLOTS = {"A": (-185, 35), "B": (-185, 35), "C": (-35, 185), "D": (-35, 185)}
TUPLE_FIELDS = ("left", "right", "near", "far", "rim", "lower")
FIELDS = (
    "runner0",
    "runner1",
    "carrier",
    "ledge",
    *(c + f for c, f in product(LETTERS, TUPLE_FIELDS)),
)
MARGINS = tuple(f"guard_{c}" for c in "abcd")
CAL_POINTS = (-290, 290)
CAL_Z = (80, 1080)


def state(runners: tuple[int, int]) -> dict[str, int]:
    values = dict(
        zip(
            FIELDS,
            (
                *runners,
                HEIGHT,
                LE,
                *(
                    value
                    for c in LETTERS
                    for value in (
                        *SLOTS[c],
                        *SLOTS[c],
                        RIM_HEIGHTS[c],
                        RIM_HEIGHTS[c] - DEPTH,
                    )
                ),
            ),
            strict=True,
        )
    )
    return values


BASE_WORLD = state((-185, 35))
TWIN_WORLD = state((-35, 185))
SWAPPED_SLOTS = BASE_WORLD | {
    c + k: BASE_WORLD[other + k]
    for c, other in (("A", "D"), ("D", "A"), ("B", "C"), ("C", "B"))
    for k in TUPLE_FIELDS[:4]
}
RAISED_BLUE = BASE_WORLD | {"Crim": 650, "Clower": 370, "Drim": 500, "Dlower": 220}
CONTROLS = {
    "reverse_runners": (TWIN_WORLD, "A"),
    "other_slots": (SWAPPED_SLOTS, "A"),
    "other_levels": (RAISED_BLUE, "C"),
}


def slot_centres(world: dict[str, int], c: str, side: int) -> tuple[int, int]:
    keys = ("left", "right") if side < 0 else ("near", "far")
    return world[c + keys[0]], world[c + keys[1]]


def seated(world: dict[str, int], c: str) -> bool:
    return all(
        abs(world["runner" + str(i)] - v) + (RUNNER_WIDTH / 2) < SLOT_HALF_WIDTH
        for side in (-1, 1)
        for i, v in enumerate(slot_centres(world, c, side))
    )


def margin(world: dict[str, int], c: str) -> int:
    shape = "lower" if seated(world, c) else "rim"
    return world[c + shape] + world["carrier"] - world["ledge"]


def answer(world: dict[str, int]) -> str:
    return "".join(c for c in LETTERS if margin(world, c) > 0)


def plan_y(scene: Space, prefix: str, x: float, z: float) -> tuple[str, str]:
    points = ("low", "high")
    scene.box((x, 0, z), (0.018, 0.625, 0.018), SILVER, "Fixed front-to-back ruler")
    for i in range(-5, 6):
        scene.box(
            (x + 0.021, 0.050 * i, z),
            (0.034, 0.005, 0.015),
            DARK,
            "50 mm ruler graduation",
        )
    for tag, y, color in zip(points, CAL_POINTS, (PALETTE[3], PALETTE[0]), strict=True):
        scene.mark(prefix + tag, (x, y / 1000, z), color, 0.0118)
    return tuple(prefix + tag for tag in points)


def loaded_carrier(
    scene: Space, world: dict[str, int]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    x, y = PREP_X, 0.0
    floor = RUNNER_BOTTOM / 1000
    top = floor + world["carrier"] / 1000
    inside = floor + 0.057
    scene.box(
        (x, y, (top + inside) / 2),
        (0.51, 0.500, top - inside),
        COVER,
        "Red grip carrier body",
    )
    scene.box(
        (x, y, top - 0.013), (0.51, 0.500, 0.026), COVER, "Actual carrier top lip"
    )
    for xx in (x - 0.079, x + 0.079):
        scene.box(
            (xx, -0.268, top - 0.075),
            (0.052, 0.083, 0.044),
            RED,
            "Fastened handle brackets",
        )
    scene.box(
        (x, -0.30, top - 0.075), (0.21, 0.040, 0.044), RED, "Actual red carrying handle"
    )
    for off in (-0.229, 0.229):
        for xx in (x - 0.220, x + 0.220):
            scene.box(
                (xx, off, inside / 2),
                (0.031, 0.026, inside),
                BASE,
                "Upright bench support under body corners",
            )
    runner_marks = []
    for i in (0, 1):
        pos = world[f"runner{i}"] / 1000
        row = f"wheel{i}"
        scene.box(
            (x, pos, floor + 0.031),
            (0.74, 0.04, 0.062),
            SLATE,
            "Actual full transverse runner",
        )
        for tag, yp in (("lo", pos - 0.011), ("hi", pos + 0.011)):
            marker = row + tag
            scene.mark(marker, (x + 0.035, yp, floor + 0.011), PALETTE[6], 0.0075)
            runner_marks.append(marker)
    anchors = plan_y(scene, "u", x - 0.491, 0.57)
    z_keys = ("ctop", "cbase")
    for key, z in zip(z_keys, (top, floor), strict=True):
        scene.mark(key, (x - 0.273, -0.276, z), PALETTE[1], 0.0145, face="front")
        scene.box(
            (x - 0.252, -0.258, z - 0.012),
            (0.06, 0.025, 0.024),
            DARK,
            "True carrier-height witness tab",
        )
    return (*anchors, *runner_marks), z_keys


def horizontal_evidence(
    scene: Space, world: dict[str, int], letter: str
) -> tuple[str, ...]:
    x = CENTERS[letter]
    z = world[letter + "rim"] / 1000
    lower = world[letter + "lower"] / 1000
    steel = SKIN[letter]
    # The genuine pads are interrupted at each through-slot across their entire width.
    fore = -0.30
    marks = []
    for side in (-1, 1):
        centers = slot_centres(world, letter, side)
        runs = [
            (v / 1000 - SLOT_HALF_WIDTH / 1000, v / 1000 + SLOT_HALF_WIDTH / 1000)
            for v in centers
        ]
        extents = [(-0.30, runs[0][0]), (runs[0][1], runs[1][0]), (runs[1][1], 0.30)]
        xx = x + side * sum(SLOT_X) / 2
        for a, b in extents:
            scene.box(
                (xx, (a + b) / 2, z - 0.014),
                (0.11, b - a, 0.028),
                steel,
                "Upper level actual side pad",
            )
        for i, (a, b) in enumerate(runs):
            for end, py in (("lo", a), ("hi", b)):
                label = f"{letter}{side:+d}{i}{end}"
                offset = SLOT_OUTSET / 1000 * (-1 if end == "lo" else 1)
                scene.mark(label, (xx, py + offset, z - 0.0075), PALETTE[6], 0.0125)
                marks.append(label)
        # Outer support posts avoid both slot tracks; the central opening stays clear underneath.
        for pos in (-0.280, 0.284):
            scene.box(
                (x + side * 0.39, pos, (z + 0.14) / 2),
                (0.04, 0.040, z - 0.14),
                steel,
                "Corner upright",
            )
        # Shallow front ear allows sight of the true upper pad height.
        scene.box(
            (xx, fore - 0.027, z - 0.012),
            (0.15, 0.078, 0.024),
            steel,
            "Upper pad leading evidence tab",
        )
    scene.box(
        (x, 0, lower - 0.014), (0.812, 0.588, 0.028), SILVER, "Actual lower seat deck"
    )
    for side in (-1, 1):
        scene.box(
            (x + side * 0.337, fore - 0.024, lower - 0.011),
            (0.12, 0.070, 0.022),
            steel,
            "Connected lower deck leading tabs",
        )
    # A narrow rear brace sits behind the carrier travel and out of the forward grip.
    scene.box(
        (x, 0.323, lower + 0.071), (0.814, 0.038, 0.148), steel, "Basket rear brace"
    )
    for prefix, elevation in (("rim", z), ("lower", lower)):
        key = letter + prefix
        scene.mark(
            key, (x - 0.334, fore - 0.071, elevation), PALETTE[6], 0.017, face="front"
        )
    scene.box((x, -0.405, 0.161), (0.42, 0.052, 0.050), steel, "Basket name rail")
    scene.label(
        OPTIONS[letter].split()[0].upper(), (x, -0.438, 0.165), 0.060, face="front"
    )
    # A duplicate horizontal badge can be matched without reasoning about rim heights.
    scene.box(
        (x, -0.376, 0.200),
        (0.41, 0.111, 0.022),
        steel,
        "Basket name badge for overhead camera",
    )
    scene.label(
        OPTIONS[letter].split()[0].upper(), (x, -0.376, 0.222), 0.061, color=PALETTE[6]
    )
    return tuple(marks)


def levels(scene: Space) -> tuple[str, ...]:
    lx, y = -2.88, -0.463
    z0, z1 = (z / 1000 for z in CAL_Z)
    scene.box(
        (lx, y, (z0 + z1) / 2),
        (0.029, 0.041, z1 - z0),
        SILVER,
        "Common floor height ruler",
    )
    for z in range(1, 10):
        scene.box(
            (lx + 0.039, y - 0.018, z * 0.1 + 0.08),
            (0.065, 0.025, 0.018),
            DARK,
            "100 mm vertical graduation",
        )
    for key, z, c in (("zlo", z0, PALETTE[3]), ("zhi", z1, PALETTE[0])):
        scene.mark(key, (lx, y - 0.029, z), c, 0.017, face="front")
    return ("zlo", "zhi")


def service_area(scene: Space, world: dict[str, int]) -> tuple[str, ...]:
    z = world["ledge"] / 1000
    scene.floor((0, 0), (6.22, 3.95), color=STONE)
    scene.box((0.4, 0.78, z - 0.034), (4.0, 0.376, 0.068), TIMBER, "Serving ledge")
    scene.mark("ledge", (-0.95, 0.564, z), PALETTE[1], 0.017, face="front")
    scene.label("SERVING LEDGE", (1.17, 0.78, z + 0.009), 0.073)
    scene.box(
        (0.35, 0, 0.108), (4.05, 0.954, 0.064), TIMBER, "Rack stops below both decks"
    )
    for x in (-1.16, 0.49, 1.75):
        scene.box((x, 0.04, 0.043), (0.12, 0.74, 0.086), DARK, "Rack feet")
    scene.box((0.14, 1.42, 0.38), (5.63, 0.145, 0.76), MED, "Café rear wall")
    scene.clutter((2.49, 0.67, 0.29), size=(0.68, 0.49, 0.58))
    scene.clutter((-1.35, -0.94, 0.13), size=(0.44, 0.36, 0.26))
    return (*levels(scene), "ledge")


def spare(scene: Space) -> None:
    scene.floor((25, 0), (5.2, 3.85), color=STONE)
    scene.box(
        (25.1, 0, 0.54), (2.58, 0.85, 0.12), TIMBER, "Unconnected spare prep table"
    )
    for x in (24.08, 26.12):
        scene.box((x, 0.03, 0.251), (0.16, 0.65, 0.503), BASE, "Separate table legs")
    scene.box(
        (25.2, -0.13, 0.663),
        (0.62, 0.43, 0.115),
        COVER,
        "Loose spare covered carrier with no red grip",
    )
    scene.box(
        (25.2, -0.13, 0.729), (0.64, 0.45, 0.025), SILVER, "Closed spare case lid"
    )
    scene.clutter((24.11, 0.07, 0.735), size=(0.34, 0.34, 0.27))
    scene.cylinder((25.96, 0.06, 0.68), 0.107, 0.16, DARK, "Cup on detached bench")


def draw(world: dict[str, int]) -> Space:
    scene = Space(lighting=(0.53, 215))
    scene.lamp((PREP_X - 0.30, -0.39, 0.29), (PREP_X, 0, 0.65), 22, 1.15)
    scene.lamp((0.46, -2.35, 1.95), (0.46, 0, 0.45), 125, 4)
    underside, profile = loaded_carrier(scene, world)
    side_cal = service_area(scene, world)
    tray = []
    for letter in RACK_ORDER:
        tray += horizontal_evidence(scene, world, letter)
    plan_cal = plan_y(scene, "s", 2.26, 0.195)
    spare(scene)
    scene.shot(
        (PREP_X, 0, 0.22), (PREP_X, 0, 0.64), 1.22, *underside, height_pixels=1380
    )
    scene.shot((27.43, -3.18, 2.68), (25.15, 0.13, 0.55), 4.24, height_pixels=810)
    scene.shot((0.46, 0, 4), (0.46, 0, 0), 4.55, *plan_cal, *tray, height_pixels=1000)
    z_marks = tuple(
        f"{letter}{part}" for letter, part in product(LETTERS, ("rim", "lower"))
    )
    scene.shot(
        (-0.27, -6, 0.58),
        (-0.27, 0, 0.58),
        5.46,
        *side_cal,
        *profile,
        *z_marks,
        height_pixels=650,
    )
    return scene


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
