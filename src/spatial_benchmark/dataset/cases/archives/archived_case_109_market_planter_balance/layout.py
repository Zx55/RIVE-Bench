"""Market stall and four interchangeable bases for a lightweight display top."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "market_planter_balance"
QUERY = "one_load_four_foot_equilibrium"
TITLE = "Market table with a heavy urn"
QUESTION = (
    "Ignore the weight of the tabletop and its base. The urn's weight acts through "
    "its center. Fasten each base under the top at its marked position. "
    "The feet can push on the floor but cannot hold it down. Which base keeps the "
    "top from tipping? Choose one."
)
OPTIONS = {letter: f"Base {letter}" for letter in "ABCD"}
FIELDS = (
    "loadX",
    "loadY",
    "leftA",
    "rightA",
    "leftB",
    "rightB",
    "leftC",
    "rightC",
    "leftD",
    "rightD",
    "front",
    "rear",
)
LEFT_REFERENCE = -1.15
RIGHT_REFERENCE = 1.23
FRONT_REFERENCE = -0.58
REAR_REFERENCE = 0.58
FRAME_X = (LEFT_REFERENCE, RIGHT_REFERENCE)
FRAME_Y = (FRONT_REFERENCE, REAR_REFERENCE)
WOOD = (152, 111, 69)
IRON = (64, 77, 74)
CEMENT = (166, 169, 155)
CERAMIC = (91, 130, 108)
BOLT = (250, 95, 82)
REFERENCE = (52, 193, 205)
PIN = (87, 223, 120)
URN = (254, 203, 63)
BASE = dict(
    zip(
        FIELDS,
        (
            -310,
            30,
            -1020,
            -600,
            -540,
            -50,
            80,
            620,
            710,
            1180,
            -480,
            480,
        ),
        strict=True,
    )
)
WORLDS = {"base": BASE, "twin": BASE | {"loadX": 310}}
STATIONS = ((5.1, -1.2), (8.5, -1.2), (5.1, 1.28), (8.5, 1.28))
SOURCE = (1, 3)
RELEASE = (1, 2, 3)


def verdict(w: dict[str, int]) -> str:
    return "".join(
        letter
        for letter in OPTIONS
        if w[f"left{letter}"] < w["loadX"] < w[f"right{letter}"]
        and w["front"] < w["loadY"] < w["rear"]
    )


def datum(s: Space, prefix: str, x: float, y: float, z: float) -> tuple[str, ...]:
    keys = (prefix + "sw", prefix + "se", prefix + "nw")
    s.mark(keys[0], (x + LEFT_REFERENCE, y + FRONT_REFERENCE, z), BOLT, 0.038)
    s.mark(keys[1], (x + RIGHT_REFERENCE, y + FRONT_REFERENCE, z), REFERENCE, 0.038)
    s.mark(keys[2], (x + LEFT_REFERENCE, y + REAR_REFERENCE, z), REFERENCE, 0.038)
    return keys


def market(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((4.3, 0.0), (13.8, 8), color=CEMENT)
    for i in range(-4, 15):
        s.box(
            (float(i), 0, 0.003), (0.012, 7.9, 0.002), (123, 127, 117), "Paving joint"
        )
    for y in range(-4, 5):
        s.box(
            (4, float(y), 0.004), (13.6, 0.012, 0.002), (123, 127, 117), "Paving joint"
        )
    s.box((0.18, 0.0, 0.91), (2.64, 1.35, 0.08), WOOD, "Light display top")
    for x in (-0.84, 1.12):
        for y in (-0.48, 0.48):
            s.box((x, y, 0.45), (0.085, 0.085, 0.85), IRON, "Stall display leg")
    top_keys = datum(s, "tray", 0, 0, 0.955)
    x, y = w["loadX"] / 1000, w["loadY"] / 1000
    s.cylinder((x, y, 1.18), 0.27, 0.45, CERAMIC, "Heavy ceramic urn")
    s.cylinder((x, y, 1.43), 0.29, 0.06, (78, 115, 83), "Urn rim")
    s.cylinder((x, y, 1.465), 0.236, 0.018, (67, 56, 43), "Urn soil")
    s.mark("urn", (x, y, 1.48), URN, 0.056)
    s.label("URN DISPLAY", (0.13, -0.82, 1.005), 0.13)
    s.clutter((-2.40, 0.92, 0.32), WOOD, (0.82, 0.59, 0.64))
    s.clutter((2.04, -0.98, 0.24), (117, 139, 125), (0.88, 0.55, 0.48))
    s.box((-0.3, 2.19, 0.51), (2.8, 0.60, 0.10), WOOD, "Empty produce bench")
    s.clutter((0.54, 2.21, 0.79), (94, 132, 115), (0.69, 0.34, 0.45))
    s.clutter((3.2, 2.7, 0.36), (126, 116, 82), (1.0, 0.65, 0.72))
    shot_keys = []
    for i, (letter, (u, v)) in enumerate(zip(OPTIONS, STATIONS, strict=True)):
        this = datum(s, letter, u, v, 0.021)
        shot_keys.extend(this)
        color = PALETTE[i]
        s.box(
            (u + 0.02, v - 0.71, 0.055), (2.52, 0.1, 0.10), WOOD, "Front locator edge"
        )
        s.box((u - 1.2, v + 0.02, 0.055), (0.08, 1.42, 0.10), WOOD, "Side locator edge")
        left, right = w[f"left{letter}"] / 1000, w[f"right{letter}"] / 1000
        for side, dx in (("l", left), ("r", right)):
            for end, dy in (("f", w["front"] / 1000), ("b", w["rear"] / 1000)):
                s.cylinder(
                    (u + dx, v + dy, 0.075),
                    0.045,
                    0.145,
                    color,
                    "Rounded floor contact",
                )
                name = letter + side + end
                s.mark(name, (u + dx, v + dy, 0.15), PIN, 0.027)
                shot_keys.append(name)
            s.beam(
                (u + dx, v - 0.48, 0.095),
                (u + dx, v + 0.48, 0.095),
                0.05,
                IRON,
                "Quiet steel brace",
            )
        s.beam(
            (u + left, v - 0.42, 0.09),
            (u + right, v - 0.42, 0.09),
            0.05,
            IRON,
            "Base cross link",
        )
        s.beam(
            (u + left, v + 0.42, 0.09),
            (u + right, v + 0.42, 0.09),
            0.05,
            IRON,
            "Base cross link",
        )
        s.label(letter, (u + 0.0, v + 0.78, 0.026), 0.22)
    s.shot((0, 0.0, 10), (0, 0.0, 0), 3.45, *top_keys, "urn")
    s.shot((-0.4, 4.55, 0.95), (-0.4, 1.5, 0.24), 2.0)
    s.shot((6.81, 0.02, 13), (6.81, 0.02, 0), 6.4, *shot_keys, height_pixels=890)
    return s


def layout() -> Record:
    return make_layout(FIELDS, WORLDS, market, verdict)
