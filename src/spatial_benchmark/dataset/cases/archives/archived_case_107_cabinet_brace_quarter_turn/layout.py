"""World geometry and registered source observations for cabinet brace and swept box clearance."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("clearance",)
BASE_WORLD = {"clearance": 10}
TWIN_WORLD = {"clearance": 12}
CONTROLS = {"use_full_shelf_gauge": (TWIN_WORLD, "ACD")}
DIMENSIONS = {"A": (6, 6), "B": (9, 9), "C": (11, 2), "D": (4, 5)}
UNIT = 0.365


def answer(state: dict[str, int]) -> str:
    return "".join(
        k for k, (a, b) in DIMENSIONS.items() if a * a + b * b < state["clearance"] ** 2
    )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((-1.9, 0), (30.8, 18.4), z=-0.44)
    front = 2.45 - 0.95
    s.box((0.0, 2.45, 0.64), (12.55, 3.55, 0.24), TIMBER, "Deep cabinet shelf floor")
    s.box(
        (0.0, 2.45, 11.25), (12.55, 3.55, 0.30), TIMBER, "Sheltered cabinet top canopy"
    )
    s.box((0.0, 4.21, 5.95), (12.55, 0.19, 10.30), STONE, "Cabinet back")
    s.box((-6.17, 2.44, 5.95), (0.21, 3.53, 10.30), TIMBER, "Cabinet left wall")
    s.box((6.17, 2.44, 5.95), (0.21, 3.53, 10.30), TIMBER, "Cabinet right wall")
    actual = state["clearance"] * UNIT
    s.box(
        (actual + 0.11, 2.62, 4.63),
        (0.22, 2.80, 6.18),
        PALETTE[1],
        "Finite full-height internal brace",
    )
    s.cylinder((0, 2.47, 6.08), 0.47, 0.18, BASE, "Centering cradle")
    s.beam(
        (0, -0.02, 6.20),
        (0, 2.45, 6.20),
        0.114,
        PALETTE[0],
        "Fixed rotation axis through box center",
    )
    for n in range(13):
        s.box(
            (n * UNIT, front, 2.02),
            (0.024, 0.246, 0.180 if n % 2 == 0 else 0.115),
            PALETTE[6],
            "Working depth rail tick",
        )
    s.box((2.28, front, 1.91), (5.21, 0.23, 0.11), BASE, "Registered depth rail")
    for key, x, hue in (
        ("zero", 0.0, PALETTE[2]),
        ("ref", 12 * UNIT, PALETTE[3]),
        ("brace", actual, PALETTE[1]),
    ):
        z = 2.32 if key == "brace" else 2.07
        s.mark(key, (x, front - 0.48, z), hue, 0.112, face="front")
    s.box((0, -0.42, 6.20), (2.30, 0.13, 2.30), BASE, "Fixed stop disc behind guard")
    for i in range(7):
        from math import cos, sin, pi

        r = 0.87
        theta = i * pi / 12
        s.box(
            (r * cos(theta), -0.506, 6.20 + r * sin(theta)),
            (0.11, 0.051, 0.11),
            PALETTE[6],
            "Physical quarter-turn end-stop arc",
        )
    s.beam((0, -0.52, 6.20), (1.0, -0.52, 6.20), 0.082, PALETTE[0], "Start detent")
    s.beam(
        (0, -0.52, 6.20),
        (0, -0.52, 7.20),
        0.082,
        PALETTE[1],
        "Quarter-turn stop detent",
    )
    for i, (key, (a, b)) in enumerate(DIMENSIONS.items()):
        x = (-12.10, -6.35, 1.55, 7.30)[i]
        y = -5.25
        h = b * UNIT * 2
        s.box(
            (x, y, 0.12),
            (a * UNIT * 2 + 0.26, 1.49, 0.29),
            STONE,
            "Box specimen pedestal",
        )
        s.box(
            (x, y, 0.28 + h / 2),
            (a * UNIT * 2, 1.19, h),
            PALETTE[i],
            "Rectangular box on specimen stand",
        )
        s.box(
            (x, y - 0.623, 0.74), (0.52, 0.08, 0.49), PALETTE[6], "Mounted box letter"
        )
        s.label(key, (x, y - 0.671, 0.74), 0.34, face="front")
        for u in range(-a, a + 1):
            s.box(
                (x + u * UNIT, y - 0.76, 0.278),
                (0.031, 0.22, 0.16 if u % 2 == 0 else 0.09),
                BASE,
                "Comparative box width mark",
            )
        for v in range(1, 2 * b):
            s.box(
                (x - a * UNIT, y - 0.611, 0.28 + v * UNIT),
                (0.115, 0.045, 0.024),
                PALETTE[6],
                "Comparative box height mark",
            )
    s.box((-5.57, 5.48, 0.82), (4.25, 1.56, 0.25), TIMBER, "Detached open shelf stand")
    s.box((-5.52, 5.48, 1.02), (4.4, 0.32, 0.19), PALETTE[2], "Loose long gauge")
    for off in range(13):
        s.box(
            (-7.52 + off * 0.33, 5.48, 1.127),
            (0.029, 0.17, 0.02),
            PALETTE[6],
            "Loose gauge tick",
        )
    for x, y in ((-8.3, -3.65), (7.45, -3.60), (6.89, 3.5), (-9.0, 3.3)):
        s.clutter((x, y, 0.04), size=(0.62, 0.48, 0.94))
    s.box(
        (-1.87, -3.62, 4.35),
        (27.7, 0.22, 9.30),
        BASE,
        "Opaque divider beyond the specimen stands",
    )
    s.shot((-2.10, -15.40, 4.22), (-2.10, -5.52, 3.31), 26.5, height_pixels=425)
    s.shot(
        (0.18, -10.82, 5.99),
        (0.18, 2.0, 5.74),
        16.5,
        "zero",
        "ref",
        "brace",
        ceiling=8.12,
    )
    s.shot(
        (0.14, -2.92, 6.15), (0.14, -0.45, 6.54), 5.0, height_pixels=440, ceiling=0.30
    )
    s.shot((-6.05, 5.35, 6.10), (-6.05, 5.48, 1.05), 6.2)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    shot = evidence["2"]
    zero, ref, brace = (point(shot, key)[0] for key in ("zero", "ref", "brace"))
    raw = 12 * (brace - zero) / (ref - zero)
    if abs(raw - round(raw)) > 0.21:
        raise ValueError(f"Unresolved brace position {raw}")
    return {"clearance": round(raw)}
