"""Signed paths through the water surface and two finite inspection gates."""

from fractions import Fraction as F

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

S = 0.40
TOP = 8.25
FRONT = -1.15
NEAR_DEPTH = 9
OUTER_DEPTH = 12
LETTERS = "ABCD"
SHALLOW = (3, 4, 5, 12)
STEEP = (117, 44, 3, 4)
CALIBRATION = (
    "shallowAirRun",
    "shallowAirDrop",
    "shallowWetRun",
    "shallowWetDrop",
    "steepAirRun",
    "steepAirDrop",
    "steepWetRun",
    "steepWetDrop",
)
FIELDS = (
    "air",
    *("entry" + c for c in LETTERS),
    *("aim" + c for c in LETTERS),
    "baffleLo",
    "baffleHi",
    "outerLo",
    "outerHi",
    *CALIBRATION,
)
BASE_WORLD = dict(
    zip(
        FIELDS,
        (4, 11, 29, 19, 39, 1, -1, 2, -2, 20, 39, 14, 26, *SHALLOW, *STEEP),
        strict=True,
    )
)
TWIN_WORLD = BASE_WORLD | {"air": 8}
CONTROLS = {
    "upper_spare_gauge": (TWIN_WORLD, "B"),
    "omit_baffle": (BASE_WORLD | {"baffleLo": 1, "baffleHi": 47}, "ABD"),
    "omit_outer_slot": (BASE_WORLD | {"outerLo": 1, "outerHi": 47}, "BCD"),
    "unbent_ray": (
        BASE_WORLD
        | {
            "shallowWetRun": SHALLOW[0],
            "shallowWetDrop": SHALLOW[1],
            "steepWetRun": STEEP[0],
            "steepWetDrop": STEEP[1],
        },
        "B",
    ),
    "common_shallow_aim": (
        BASE_WORLD | {"aim" + c: 1 for c in LETTERS},
        "C",
    ),
}


def slopes(state: dict[str, int], aim: int) -> tuple[F, F]:
    mode = "shallow" if abs(aim) == 1 else "steep"
    sign = 1 if aim > 0 else -1
    return (
        F(sign * state[mode + "AirRun"], state[mode + "AirDrop"]),
        F(sign * state[mode + "WetRun"], state[mode + "WetDrop"]),
    )


def crossings(state: dict[str, int], letter: str) -> tuple[F, F]:
    x, depth = state["entry" + letter], state["air"]
    air, wet = slopes(state, state["aim" + letter])
    return (
        x + depth * air + (NEAR_DEPTH - depth) * wet,
        x + depth * air + (OUTER_DEPTH - depth) * wet,
    )


def answer(state: dict[str, int]) -> str:
    accepted = []
    for c in LETTERS:
        near, outer = crossings(state, c)
        if (
            state["baffleLo"] < near < state["baffleHi"]
            and state["outerLo"] < outer < state["outerHi"]
        ):
            accepted.append(c)
    return "".join(accepted)


def ticks(s: Space, start: int, stop: int, z: float, *, step: int = 1) -> None:
    for i in range(start, stop + 1, step):
        major = i % 4 == 0
        s.box(
            (i * S, FRONT, z),
            (0.025, 0.05, 0.18 if major else 0.10),
            INK,
            "Signed section tick",
        )
        if major:
            s.label(str(i), (i * S, FRONT - 0.03, z - 0.24), 0.18, face="front")


def nozzles(s: Space, state: dict[str, int]) -> None:
    s.label("NOZZLE SECTION / COMMON X SCALE", (9.6, FRONT, 9.75), 0.32, face="front")
    marks = s.mark
    scale_z = TOP - 0.32
    ticks(s, 0, 48, scale_z)
    for role, x in (("left", 0), ("right", 48)):
        marks(
            "scale_" + role,
            (x * S, FRONT - 0.10, scale_z),
            PALETTE[4],
            0.11,
            face="front",
        )
    for c, color in zip(LETTERS, PALETTE[:4], strict=True):
        x = state["entry" + c] * S
        aim = state["aim" + c]
        m, _ = slopes(state, aim)
        end = x, FRONT - 0.04, TOP
        start = x - 0.63 * float(m), FRONT - 0.04, TOP + 0.63
        s.beam(start, end, 0.21, color, "Registered incident nozzle")
        marks(
            "entry" + c, (end[0], FRONT - 0.18, end[2]), PALETTE[6], 0.092, face="front"
        )
        marks(
            "tail" + c, (start[0], FRONT - 0.18, start[2]), color, 0.092, face="front"
        )
        s.box(
            (x, FRONT + 0.04, TOP + 1.00),
            (0.46, 0.12, 0.43),
            BASE,
            "Nozzle letter bezel",
        )
        s.label(c, (x, FRONT - 0.08, TOP + 1.01), 0.32, color=PALETTE[6], face="front")


def gate(
    s: Space, name: str, depth: int, lo: int, hi: int, color: tuple[int, int, int]
) -> None:
    z = TOP - depth * S
    for start, end in ((0, lo), (hi, 48)):
        s.box(
            ((start + end) * S / 2, 0.68, z),
            ((end - start) * S, 3.65, 0.14),
            color,
            "Full-width opaque gate",
        )
    for end, x in (("Lo", lo), ("Hi", hi)):
        s.mark(name + end, (x * S, FRONT - 0.14, z), PALETTE[1], 0.10, face="front")
    s.label(
        f"{name.upper()} SLOT / DEPTH {depth}",
        ((lo + hi) * S / 2, FRONT + 0.06, z + 0.46),
        0.28,
        face="front",
    )


def calibration(s: Space, state: dict[str, int]) -> None:
    for mode, x0, label in (
        ("shallow", -21.0, "INSERT I"),
        ("steep", -13.3, "INSERT II"),
    ):
        cy = -1.70
        s.box(
            (x0 + 2.85, cy, 5.00), (7.30, 0.22, 7.20), BASE, "Calibrated chord fixture"
        )
        s.label(
            label, (x0 + 2.85, cy - 0.14, 8.18), 0.34, face="front", color=PALETTE[6]
        )
        for medium, z, caption in (("Air", 7.30, "AIR"), ("Wet", 4.34, "LIQUID")):
            key = mode + medium
            run, drop = (state[key + n] for n in ("Run", "Drop"))
            length = 2.00
            start = x0, cy - 0.14, z
            end = x0 + length * run / drop, cy - 0.14, z - length
            s.beam(start, end, 0.07, PALETTE[6], "Scribed calibration ray")
            for suffix, p in (("Start", start), ("End", end)):
                s.mark(key + suffix, p, PALETTE[1], 0.12, face="front")
            s.label(
                f"{caption}  {run} : {drop}",
                (x0 + 3.75, cy - 0.13, z + 0.22),
                0.31,
                face="front",
                color=PALETTE[6],
            )


def gauge(s: Space, state: dict[str, int]) -> None:
    cy, bottom = -0.70, TOP - 12 * S
    for i, d in enumerate((4, 8)):
        x = 21.05 + 1.95 * i
        level = TOP - d * S
        s.box(
            (x, cy + 0.22, (TOP + bottom) / 2),
            (0.29, 0.23, TOP - bottom + 0.20),
            BASE,
            "Gauge column",
        )
        s.box(
            (x, cy + 0.03, (level + bottom) / 2),
            (0.20, 0.13, level - bottom),
            PALETTE[0],
            "Gauge liquid",
        )
        s.mark(f"line{i}", (x, cy - 0.06, level), PALETTE[0], 0.104, face="front")
    for d in range(13):
        z = TOP - d * S
        s.box(
            (20.13, cy, z),
            (0.20 if d % 4 == 0 else 0.10, 0.04, 0.032),
            INK,
            "Depth calibration mark",
        )
        if d % 4 == 0:
            s.label(str(d), (19.91, cy - 0.03, z), 0.21, face="front")
    s.mark("depthTop", (20.13, cy - 0.09, TOP), PALETTE[4], 0.10, face="front")
    s.mark("depthBottom", (20.13, cy - 0.09, bottom), PALETTE[4], 0.10, face="front")
    x = 21.05 if state["air"] == 4 else 23.00
    s.beam(
        (x, cy, bottom + 0.20),
        (x, cy, bottom - 0.37),
        0.14,
        PALETTE[1],
        "Fitted return union",
    )
    s.beam(
        (x, cy, bottom - 0.37),
        (18.8, cy, bottom - 0.37),
        0.13,
        PALETTE[1],
        "Return pipe into active tank",
    )
    s.mark("union", (x, cy - 0.10, bottom - 0.35), PALETTE[1], 0.105, face="front")
    s.label("GAUGE RETURN", (21.8, cy - 0.08, TOP + 0.38), 0.30, face="front")


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((4.4, 0), (62, 16.2))
    for x in (0.04, 19.14):
        s.box((x, 0.68, 5.8), (0.13, 3.66, 4.94), BASE, "Closed lateral tank wall")
    s.box((9.6, 1.86, 5.8), (19.15, 0.18, 4.94), TIMBER, "Opaque calibrated tank back")
    nozzles(s, state)
    gate(s, "baffle", NEAR_DEPTH, state["baffleLo"], state["baffleHi"], BASE)
    gate(s, "outer", OUTER_DEPTH, state["outerLo"], state["outerHi"], STONE)
    z_scale = TOP - OUTER_DEPTH * S - 0.48
    ticks(s, 12, 32, z_scale)
    for role, x in (("left", 12), ("right", 32)):
        s.mark(
            "outer_" + role,
            (x * S, FRONT - 0.09, z_scale),
            PALETTE[4],
            0.105,
            face="front",
        )
    calibration(s, state)
    gauge(s, state)
    s.box((28.2, 0.2, 3.2), (4.8, 0.5, 4.1), TIMBER, "Disconnected service fixture")
    s.box((28.2, -0.12, 3.1), (2.45, 0.20, 1.1), BASE, "Spare aperture insert housing")
    s.label("SPARE INSERT / RACK", (28.2, -0.11, 4.5), 0.36, face="front")
    for x, y in ((-25.0, -2.0), (26.0, -4.0), (19.0, 2.3), (2.3, 2.72)):
        s.clutter((x, y, 0.35))

    def shot(x: float, z: float, width: float, height: int, *keys: str) -> None:
        s.shot((x, -27.5, z), (x, -0.8, z), width, *keys, height_pixels=height)

    shot(
        9.6,
        7.35,
        21.6,
        343,
        "scale_left",
        "scale_right",
        "baffleLo",
        "baffleHi",
        *(prefix + c for c in LETTERS for prefix in ("entry", "tail")),
    )
    shot(
        -14.25,
        5.0,
        16.3,
        655,
        *(
            key + suffix
            for key in ("shallowAir", "shallowWet", "steepAir", "steepWet")
            for suffix in ("Start", "End")
        ),
    )
    shot(21.3, 5.90, 8.15, 841, "line0", "line1", "union", "depthTop", "depthBottom")
    shot(8.8, 2.93, 10.7, 287, "outer_left", "outer_right", "outerLo", "outerHi")
    shot(28.2, 3.67, 6.35, 620)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
