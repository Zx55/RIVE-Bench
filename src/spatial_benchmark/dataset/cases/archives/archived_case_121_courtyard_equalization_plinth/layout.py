"""Water exchange through a low gate with an impermeable receiving plinth."""

from fractions import Fraction
from itertools import product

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

WATER = (49, 118, 151)
PAVING = (176, 157, 125)
BRASS = (216, 171, 68)
SLATE = (77, 102, 104)
GRASS = (104, 139, 106)
FIELDS = ("left_w", "left_d", "right_w", "right_d", "initial", "floor", "gate", *"ABCD")
BASE_WORLD = dict(zip(FIELDS, (4, 3, 2, 4, 40, 10, 13, 15, 24, 34, 32), strict=True))
TWIN_WORLD = BASE_WORLD | {"right_w": 7}
CONTROLS = {
    "gross_area": (TWIN_WORLD, "A"),
    "shallower_initial_fill": (BASE_WORLD | {"initial": 31}, "A"),
}


def level(w: dict[str, int]) -> Fraction:
    left = w["left_w"] * w["left_d"]
    right = w["right_w"] * w["right_d"]
    return Fraction(left * w["initial"] + right * w["floor"], left + right)


def answer(w: dict[str, int]) -> str:
    h = level(w)
    assert max(w["floor"], w["gate"]) < h < 50
    return "".join(letter for letter in "ABCD" if w[letter] < h)


def walls(
    s: Space, x: float, y: float, width: float, depth: float, floor: float
) -> None:
    for side in (-1, 1):
        crest = 3.85 if x > 0 and side < 0 else 5
        s.box(
            (x, y + side * (depth / 2 + 0.07), (crest + floor) / 2),
            (width + 0.14, 0.14, crest - floor),
            STONE,
            "Watertight masonry well wall",
        )
    s.box(
        (x + (-1 if x < 0 else 1) * width / 2, y, (5 + floor) / 2),
        (0.14, depth + 0.14, 5 - floor),
        STONE,
        "End wall",
    )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((1, 0), (17.5, 14), z=-0.12, color=GRASS)
    lw, ld, rw, rd = (float(w[key]) for key in FIELDS[:4])
    start, floor, gate = (w[key] / 10 for key in FIELDS[4:7])
    s.floor((-lw / 2, 0), (lw, ld), z=0, color=PAVING)
    s.floor((3.5, 0), (7, rd), z=floor, color=PAVING)
    walls(s, -lw / 2, 0, lw, ld, 0)
    walls(s, 3.5, 0, 7, rd, floor)
    s.box(
        (-lw / 2, 0, start / 2),
        (lw - 0.14, ld - 0.14, start),
        WATER,
        "Water held in the left bay",
    )
    s.box(
        (0.018, 0, (5 + gate) / 2),
        (0.082, rd, 5 - gate),
        STONE,
        "Divider above the bottom gate",
    )
    for a, b in ((-rd / 2, -0.44), (0.44, rd / 2)):
        s.box(
            (0.018, (a + b) / 2, gate / 2),
            (0.082, b - a, gate),
            STONE,
            "Divider beside low gate",
        )
    s.box(
        (0, 0, (gate + floor) / 2),
        (0.102, 0.88, gate - floor),
        SLATE,
        "Closed independently operated bottom gate",
    )
    s.beam((-0.08, -0.34, gate), (-0.08, -0.34, 5.22), 0.065, BRASS, "Gate rod")
    s.cylinder((-0.08, -0.34, 5.23), 0.22, 0.07, BASE, "Gate handle")
    if rw < 7:
        s.box(
            ((rw + 7) / 2, 0, (5 + floor) / 2),
            (7 - rw, rd, 5 - floor),
            TIMBER,
            "Solid footed plinth to full width and rim",
        )
        s.box(
            ((rw + 7) / 2, 0, 5.075),
            (7 - rw - 0.18, rd - 0.18, 0.15),
            (168, 102, 69),
            "Matt terracotta plinth coping",
        )
    for x in range(-6, 9):
        s.beam(
            (x, -3.8, -0.04),
            (x, 3.8, -0.04),
            0.024,
            BRASS,
            "Courtyard pavement metering joint",
        )
    coords = {
        "lx0": (-lw, -1.24, 5.12),
        "lx1": (0, -1.24, 5.12),
        "ly0": (-lw + 0.11, -ld / 2, 5.12),
        "ly1": (-lw + 0.11, ld / 2, 5.12),
        "rx0": (0, 0, 5.10),
        "rx1": (rw, 0, 5.17),
        "ry0": (7, -rd / 2, 5.12),
        "ry1": (7, rd / 2, 5.12),
    }
    for i, (key, p) in enumerate(coords.items()):
        s.mark(key, p, PALETTE[i], 0.105)
    s.cylinder(
        (rw, 0, 5.105),
        0.126,
        0.13,
        BRASS,
        "Peg on back edge of receiving floor section",
    )
    for x, y in ((-4.55, 0.73), (7.62, 1.84)):
        s.beam((x, y, 0), (x, y, 5.11), 0.078, BASE, "Meter staff")
        for unit in range(6):
            s.box(
                (x + 0.13, y, unit),
                (0.26, 0.074, 0.038),
                BRASS,
                "Staff meter graduation",
            )
            if unit > 0:
                s.label(
                    str(unit),
                    (x + 0.38, y - 0.049, unit),
                    0.24,
                    face="front",
                    color=INK,
                )
    s.mark("leftLow", (-4.37, 0.73, 1), PALETTE[0], 0.14)
    s.mark("leftHigh", (-4.37, 0.73, 5), PALETTE[1], 0.14)
    s.cylinder(
        (-2.2, 0.73, start + 0.013), 0.18, 0.07, BASE, "Float at instant before switch"
    )
    s.mark("water", (-2.2, 0.73, start + 0.061), PALETTE[6], 0.11)
    for i, letter in enumerate("ABCD"):
        x = 0.40 + 0.36 * i
        z = w[letter] / 10
        s.box((x, 1.83, z), (0.225, 0.15, 0.16), BASE, "Wall threshold marker base")
        s.mark(letter, (x, 1.83, z + 0.087), PALETTE[i], 0.12)
        s.label(letter, (x, 1.81, z + 0.31), 0.21, face="front", color=INK)
    for name, lev, col, x in (
        ("rightLow", 1, PALETTE[0], 7.81),
        ("rightHigh", 5, PALETTE[1], 7.81),
        ("floor", floor + 0.035, PALETTE[2], 1.83),
        ("gate", gate, PALETTE[3], 0.31),
    ):
        s.mark(name, (x, 1.83, lev), col, 0.12)
    s.beam(
        (0.31, 0, gate),
        (0.31, 1.83, gate),
        0.115,
        SLATE,
        "Datum brace at the upper edge of the low gate",
    )
    s.floor((-5.45, 4.85), (3.5, 3.2), z=-0.02, color=PAVING)
    s.box(
        (-5.45, 4.85, 0.86),
        (2.85, 1.24, 0.13),
        TIMBER,
        "Thin loose platform on support rack",
    )
    for x in (-6.63, -4.24):
        s.box((x, 4.85, 0.40), (0.20, 1.01, 0.80), SLATE, "Separate equipment rack leg")
    for x, y in ((-5.9, 2), (4.6, -3.7), (6.1, 3.2), (-3.9, -3.2)):
        s.clutter((x, y, 0.24), size=(0.54, 0.49, 0.45))
    s.shot((-2.25, -8.76, 17), (-2.25, 0.07, 2.54), 7.2, "leftLow", "leftHigh", "water")
    s.shot((1.45, 0, 29), (1.45, 0, 0), 13.1, *coords)
    s.shot(
        (4.00, -18.40, 21),
        (4.00, 1.33, 2.95),
        10.5,
        "rightLow",
        "rightHigh",
        "floor",
        "gate",
        *"ABCD",
    )
    s.shot((-9.5, 8.24, 3.72), (-5.45, 4.85, 0.58), 4.9)
    return s


def height(frame: Record, key: str, low: str, high: str, offset: float = 0) -> float:
    p, a, b = (point(frame, name)[1] for name in (key, low, high))
    if abs(b - a) <= 28:
        raise ValueError("The water and wall staff need a registered height baseline.")
    return 1 + 4 * (p - a) / (b - a) - offset


def observed(e: Record) -> dict[str, int]:
    plan = e["2"]
    d = {}
    for name, keys, axis in (
        ("left_w", ("lx0", "lx1"), 0),
        ("left_d", ("ly0", "ly1"), 1),
        ("right_w", ("rx0", "rx1"), 0),
        ("right_d", ("ry0", "ry1"), 1),
    ):
        a, b = (point(plan, k)[axis] for k in keys)
        delta = abs(b - a) * 13.1 / 1120
        if abs(delta - round(delta)) > 0.18:
            raise ValueError(
                f"The measured section for {name} misses its calibrated edges."
            )
        d[name] = round(delta)
    d["initial"] = round(10 * height(e["1"], "water", "leftLow", "leftHigh", 0.061))
    for key in ("floor", "gate", *"ABCD"):
        # The rear wall bands share a calibrated front-to-back coordinate.
        d[key] = round(
            10
            * height(
                e["3"], key, "rightLow", "rightHigh", 0.087 if key in "ABCD" else 0
            )
        )
    return d


def audit(e: Record) -> Record:
    d = observed(e)
    choices = [(-0.07, 0.07)] * 4 + [(-1, 1)] * 5
    intervals = {letter: [] for letter in "ABCD"}
    for d0, d1, d2, d3, df, dl, da, db, dc in product(*choices):
        left = (d["left_w"] + d0) * (d["left_d"] + d1)
        right = (d["right_w"] + d2) * (d["right_d"] + d3)
        h = (left * (d["initial"] + df) + right * (d["floor"] + dl)) / (left + right)
        if h <= d["gate"] + 1:
            raise ValueError("The communicating gate lacks positive immersion.")
        for letter, dx in zip("ABCD", (da, db, dc, da), strict=True):
            intervals[letter].append((h - d[letter] - dx) / 10)
    bounds = {letter: [min(v), max(v)] for letter, v in intervals.items()}
    if any(lo <= 0 <= hi for lo, hi in bounds.values()):
        raise ValueError(f"Settled surface does not resolve all marks {bounds}.")
    return {"surface_minus_mark_under_registration_guard_m": bounds}


def decode(evidence: Record) -> dict[str, int]:
    return observed(evidence)


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
