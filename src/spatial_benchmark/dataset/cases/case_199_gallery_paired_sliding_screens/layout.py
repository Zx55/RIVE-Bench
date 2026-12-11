"""Two lobby galleries with coupled shutter closure intervals."""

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

WINDOWS = {
    "A": (7, 35, 52, 83),
    "B": (19, 55, 34, 70),
    "C": (0, 18, 33, 67),
    "D": (52, 82, 61, 90),
}
WIDTH = 1800
FRAME = 106.0
GOLD = (221, 174, 47)
BRICK = (174, 91, 66)
STEEL = (125, 153, 155)
FIELDS = ("reverse", *(letter + str(i) for letter in WINDOWS for i in range(4)))
BASE_WORLD = {"reverse": 0} | {
    letter + str(i): value
    for letter, values in WINDOWS.items()
    for i, value in enumerate(values)
}
TWIN_WORLD = BASE_WORLD | {"reverse": 1}
CONTROLS = {
    "opposed_belt": (TWIN_WORLD, "CD"),
    "first_B_short": (BASE_WORLD | {"B1": 31}, "ABC"),
}


def intervals(w: dict[str, int], letter: str) -> tuple[int, int, int, int]:
    a, b, c, d = (w[letter + str(i)] for i in range(4))
    return (a, b, 100 - d, 100 - c) if w["reverse"] else (a, b, c, d)


def answer(w: dict[str, int]) -> str:
    return "".join(
        letter
        for letter in WINDOWS
        if (t := intervals(w, letter)) and min(t[1], t[3]) < max(t[0], t[2])
    )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((47, 0), (105, 24), z=0, color=STONE)
    s.floor((47, -7.2), (101, 6.1), z=0.021, color=(185, 176, 148))
    s.floor((47, 7.2), (101, 6.1), z=0.021, color=(185, 176, 148))
    s.floor((-3.8, 0), (4.6, 19.6), z=0.020, color=(185, 176, 148))
    s.label("LOBBY", (-3.63, -3.55, 0.031), 1.13, color=INK)
    for row, y in enumerate((-4.0, 4.0)):
        sign = -1 if row == 0 else 1
        s.box(
            (47, y, 3.72),
            (95.4, 1.62, 0.22),
            STEEL,
            "Shutter housing roof above the viewport",
        )
        lane = y + sign * 3.1
        s.beam(
            (-0.25, lane, 0.14),
            (9.75, lane, 0.14),
            0.10,
            BASE,
            "Common physical end-stop span",
        )
        for i, x in enumerate((-0.25, 9.75)):
            color = GOLD if i == 0 else PALETTE[0]
            s.box((x, lane, 0.20), (0.60, 0.38, 0.22), color, "Travel end-stop block")
            s.mark(f"row{row}limit{i}", (x, lane, 0.32), color, 0.32)
            s.label(
                "START" if i == 0 else "STOP",
                (x, lane + sign * 0.59, 0.024),
                0.42,
                color=INK,
            )
        for x in (11, 35, 59, 83):
            s.lamp((x, y + sign * 2.85, 3.36), (x, y, 0), 1160, 7)
    for boundary in (-1, 23, 47, 71, 95):
        s.box(
            (boundary, 0, 0.62),
            (0.32, 8.18, 1.24),
            STEEL,
            "Partition dividing rooms with no bypass",
        )
    for i, letter in enumerate(WINDOWS):
        x0, x1 = -1 + 24 * i, 23 + 24 * i
        gate = x0 + 11
        tint = PALETTE[i]
        s.floor(
            ((x0 + x1) / 2, 0),
            (23.6, 7.9),
            z=0.018,
            color=(174 + i * 11, 170 + i * 5, 149 + i * 6),
        )
        s.label(letter, (gate, 0, 0.035), 1.25, color=INK)
        s.box(
            (x0 + 2.3, 1.71, 0.47),
            (2.14, 1.10, 0.95),
            TIMBER,
            "Room exhibit pedestal off every route",
        )
        s.clutter((x1 - 2.3, -1.4, 0.49), color=TIMBER, size=(1.22, 0.88, 0.92))
        for row, y in enumerate((-4.0, 4.0)):
            left, right = gate - 1.2, gate + 1.2
            s.box(
                (gate, y, 0.035),
                (2.26, 4.6, 0.024),
                tint,
                "Paving approach from lane through portal",
            )
            for a, b in ((x0, left), (right, x1)):
                s.box(
                    ((a + b) / 2, y, 0.58),
                    (b - a, 0.37, 1.16),
                    STEEL,
                    "Wall beside finite portal",
                )
            a, b = (w[letter + str(row * 2 + i0)] / 10 for i0 in (0, 1))
            start = 10 if row == 1 and w["reverse"] else 0
            bl, br = left - b + start, right - a + start
            slide_y = y + (0.35 if row == 1 else -0.35)
            s.beam(
                (x0 + 0.3, slide_y, 1.47),
                (x1 - 0.2, slide_y, 1.47),
                0.10,
                BASE,
                "Shutter guide rail with marked travel",
            )
            s.box(
                ((bl + br) / 2, slide_y, 0.68),
                (br - bl, 0.25, 1.36),
                tint,
                "Moving plate blocking full opening",
            )
            for name, x, pos, z, hue in (
                ("p0", left, y, 1.79, GOLD),
                ("p1", right, y, 1.79, GOLD),
                ("s0", bl, slide_y, 1.54, tint),
                ("s1", br, slide_y, 1.54, tint),
            ):
                s.mark(str(row) + letter + name, (x, pos, z), hue, 0.30)
            s.label(
                letter,
                (gate, y + (-1.22 if row == 0 else 1.22), 0.044),
                0.77,
                color=INK,
            )
    # Same keyed pair of equal-diameter drums, in the adjacent drive room.
    sx, sy = -12.3, -1.5
    s.floor((sx, sy), (9.8, 7.8), z=0.0, color=STONE)
    s.box((sx, sy, 0.50), (6.6, 3.31, 1.0), TIMBER, "Drive mounting plate")
    for x in (sx - 2.7, sx + 2.7):
        s.cylinder((x, sy, 1.21), 0.85, 0.40, BASE, "Equal-diameter keyed drum")
        s.cylinder((x, sy, 1.44), 0.60, 0.11, STEEL, "Fitted pulley hub")
    right_band = -0.71 if w["reverse"] else 0.71
    for i, (y0, y1) in enumerate(((0.71, right_band), (-0.71, -right_band))):
        z = 1.42 + i * 0.05
        s.beam(
            (sx - 2.67, sy + y0, z),
            (sx + 2.67, sy + y1, z),
            0.125,
            BRICK if i == 0 else BASE,
            "Two installed belt runs",
        )
    s.mark("driveL", (sx - 2.24, sy + 0.71, 1.51), PALETTE[6], 0.20)
    s.mark("driveR", (sx + 2.24, sy + right_band, 1.51), PALETTE[6], 0.20)
    s.floor((-12, 8.74), (8.5, 5), z=0.0, color=STONE)
    s.box((-12, 8.74, 0.30), (6.8, 3.3, 0.60), TIMBER, "Storage rack")
    for x, y, col in ((-13.3, 8.55, BASE), (-11.06, 8.55, BASE)):
        s.cylinder((x, y, 0.73), 0.69, 0.19, col, "Removed spare drive loop")
    s.shot((47, 0, 42), (47, 0, 0), 107, height_pixels=792)
    for row, (y, h) in enumerate(((-5.7, 247), (5.7, 247))):
        keys = tuple(
            str(row) + letter + key
            for letter in WINDOWS
            for key in ("p0", "p1", "s0", "s1")
        )
        s.shot(
            (47, y, 3.46),
            (47, y, 0),
            FRAME,
            *keys,
            f"row{row}limit0",
            f"row{row}limit1",
            height_pixels=h,
        )
    s.shot((sx, sy, 18), (sx, sy, 0), 8.6, "driveL", "driveR")
    s.shot((-7.3, 5.81, 5.25), (-12, 8.74, 0.4), 7.3)
    return s


def values(e: Record) -> tuple[dict[str, int], dict[str, float]]:
    left, right = (point(e["4"], k)[1] for k in ("driveL", "driveR"))
    if 6 < abs(left - right) < 20:
        raise ValueError("The belt branch does not fix same or reversed phase.")
    rev = int(abs(left - right) >= 20)
    units = {}
    for row in (0, 1):
        frame = e[str(2 + row)]
        travel = (
            abs(point(frame, f"row{row}limit1")[0] - point(frame, f"row{row}limit0")[0])
            * FRAME
            / WIDTH
        )
        if abs(travel - 10) > 0.39:
            raise ValueError(
                "The RGB stops do not fix a ten-unit travel for both rails."
            )
        for letter in WINDOWS:
            p0, p1, s0, s1 = (
                point(frame, str(row) + letter + k)[0] for k in ("p0", "p1", "s0", "s1")
            )
            if p1 - p0 < 16 or s1 - s0 < p1 - p0:
                raise ValueError("The finite portal and shaft sweep are unresolved.")
            initial = 10 * rev if row == 1 else 0
            units[letter + str(2 * row)] = (p1 - s1) * FRAME / WIDTH + initial
            units[letter + str(2 * row + 1)] = (p0 - s0) * FRAME / WIDTH + initial
    w = {"reverse": rev} | {name: round(value * 10) for name, value in units.items()}
    return w, units


def decode(e: Record) -> dict[str, int]:
    # Quantization represents the authored exhibit stop bins, not the
    # uncertainty margin of the answer. The exact signed sweep is separately guarded.
    return values(e)[0]


def audit(e: Record) -> Record:
    w, read = values(e)
    measured = {}
    allowance = 6 * FRAME / WIDTH
    for letter in WINDOWS:
        t = [read[letter + str(i)] for i in range(4)]
        actual = []
        for *offsets, stop in product((-allowance, allowance), repeat=5):
            a, b, c, d = (v + error for v, error in zip(t, offsets, strict=True))
            if w["reverse"]:
                c, d = 10 + stop - d, 10 + stop - c
            overlap = min(b, d, 10 + stop) - max(a, c, 0)
            actual.append(overlap)
        if min(actual) <= 0 <= max(actual):
            raise ValueError(
                f"The dual closure for {letter} is not separated under native pixel uncertainty."
            )
        measured[letter] = [min(actual), max(actual)]
    return {"signed_overlap_interval": measured}


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
