"""Dry path connectivity over surveyed low points of gravel berms."""

from math import hypot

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

GRAVEL = (184, 160, 116)
WATER = (55, 119, 148)
GREEN = (95, 133, 90)
GOLD = (219, 178, 63)
ORIGINS = {
    "S": (-5, 0),
    "A": (-1, 2.8),
    "B": (-1, -2.8),
    "C": (3.1, 2.8),
    "D": (4.7, -1.0),
}
EDGES = ("SA", "SB", "AC", "AD", "CD", "BD")
FIELDS = ("level", *EDGES)
BASE_WORLD = dict(zip(FIELDS, (40, 60, 30, 50, 20, 45, 28), strict=True))
TWIN_WORLD = BASE_WORLD | {"level": 55}
CONTROLS = {
    "high_water": (TWIN_WORLD, "A"),
    "bank_ends_only": (BASE_WORLD | {"level": 0}, "ABCD"),
}


def answer(w: dict[str, int]) -> str:
    seen = {"S"}
    for _ in ORIGINS:
        seen.update(
            peer
            for path in EDGES
            if w[path] > w["level"] and seen.intersection(path)
            for peer in path
        )
    return "".join(c for c in "ABCD" if c in seen)


def berm(
    s: Space, a: tuple[float, float, float], b: tuple[float, float, float]
) -> None:
    dx, dy, dz = (q - p for p, q in zip(a, b, strict=True))
    horizontal = hypot(dx, dy)
    hyp = hypot(horizontal, dz)
    # The top is uniform across the full usable width at each station.
    shift = (
        -0.28 * dz * dx / (horizontal * hyp),
        -0.28 * dz * dy / (horizontal * hyp),
        0.28 * horizontal / hyp,
    )
    lower = tuple(p - off for p, off in zip(a, shift, strict=True))
    upper = tuple(p - off for p, off in zip(b, shift, strict=True))
    s.beam(lower, upper, 0.56, GRAVEL, "Sloping dry-season gravel berm")


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0, 0), (18, 13), z=-0.06, color=GREEN)
    s.floor((0, 0), (14, 8.9), z=0.045, color=(133, 153, 132))
    for i, (letter, (x, y)) in enumerate(ORIGINS.items()):
        color = GOLD if letter == "S" else PALETTE[i - 1]
        s.cylinder((x, y, 3.5), 0.67, 7.0, GRAVEL, "High dry gravel bar")
        s.cylinder((x, y, 6.98), 0.61, 0.075, color, "Mark fixed to gravel bar")
        s.label(letter, (x, y, 7.027), 0.39, color=INK)
        if letter == "S":
            for d in (-0.25, -0.1, 0.1, 0.25):
                s.box(
                    (x + d, y, 7.025),
                    (0.065, 0.81, 0.034),
                    INK,
                    "Striped starting rock",
                )
    for i, edge in enumerate(EDGES):
        a, b = (ORIGINS[node] for node in edge)
        crest = w[edge] / 10
        points = [
            (
                (1 - t) * a[0] + t * b[0],
                (1 - t) * a[1] + t * b[1],
                crest if 0.40 <= t <= 0.60 else 7.0,
            )
            for t in (0, 0.42, 0.58, 1)
        ]
        for x, y in zip(points, points[1:]):
            berm(s, x, y)
        x, y = ((p + q) / 2 for p, q in zip(a, b, strict=True))
        color = PALETTE[i]
        s.cylinder(
            (x, y, crest + 0.11), 0.10, 0.19, BASE, "Low berm crest locating peg"
        )
        s.mark(edge + "plan", (x, y, crest + 0.215), color, 0.13)
        face_x = x + {"CD": 0.30}.get(edge, 0.0)
        s.beam(
            (x, y, crest + 0.15),
            (face_x, y + 0.16, crest + 0.15),
            0.065,
            BASE,
            "Bolted witness arm at the same crest elevation",
        )
        s.mark(
            edge + "face", (face_x, y + 0.18, crest + 0.15), color, 0.15, face="back"
        )
        s.label(edge, (face_x, y + 0.23, crest + 0.43), 0.21, face="front", color=INK)
    s.beam(
        (-6.68, -0.36, 0.08), (-6.68, -0.36, 7.5), 0.089, TIMBER, "Pinned land datum"
    )
    for z in (2, 4, 6):
        s.box((-6.52, -0.36, z), (0.35, 0.12, 0.039), GOLD, "Datum staff height notch")
    s.mark("bankLow", (-6.49, -0.27, 2), PALETTE[6], 0.15, face="back")
    s.mark("bankHigh", (-6.49, -0.27, 6), PALETTE[6], 0.15, face="back")
    # This shore gauge is captured beyond the limits of the dry-season survey.
    level = w["level"] / 10
    s.floor((9.85, 4.65), (4.7, 3.1), z=0.03, color=GRAVEL)
    s.box(
        (9.85, 4.65, level / 2),
        (3.65, 2.22, level),
        WATER,
        "Recorded river water level",
    )
    s.beam(
        (10.80, 3.41, 0.10),
        (10.80, 3.41, 8.20),
        0.105,
        TIMBER,
        "Gauge attached to same rocky bank datum",
    )
    for z in (2, 4, 6, 8):
        s.box((11.09, 3.40, z), (0.54, 0.1, 0.035), GOLD, "Meter staff mark")
        s.label(str(z), (11.52, 3.349, z), 0.32, face="front", color=INK)
    s.mark("gLow", (11.14, 3.343, 2), PALETTE[6], 0.131, face="front")
    s.mark("gHigh", (11.14, 3.343, 6), PALETTE[6], 0.131, face="front")
    s.box(
        (9.68, 3.52, level),
        (0.38, 0.11, 0.060),
        GOLD,
        "Float lever aligned with the actual water surface",
    )
    s.mark("line", (9.68, 3.458, level), PALETTE[6], 0.13, face="front")
    s.floor((-7.6, 7.7), (3.94, 2.44), z=0.0, color=WATER)
    s.cylinder((-8.38, 7.60, 0.65), 0.71, 1.3, STONE, "Isolated boulder")
    s.beam(
        (-8.68, 7.63, 1.37), (-6.24, 7.98, 0.90), 0.35, TIMBER, "Disconnected split log"
    )
    for x, y in ((-6.3, -4.5), (1.4, 5.1), (6.6, -3.7), (-8.4, 3.3)):
        for n in range(4):
            s.cylinder(
                (x + 0.15 * n, y - 0.12 * n, 0.41),
                0.089,
                0.81,
                GREEN,
                "Bedside reed growing away from the berms",
            )
    s.shot((10.41, -11, 3.85), (10.41, 4.22, 3.85), 10.1, "gLow", "gHigh", "line")
    s.shot((-0.18, 0, 24), (-0.18, 0, 0), 14.45, *(edge + "plan" for edge in EDGES))
    s.shot(
        (1.34, 19.0, 3.62),
        (-0.18, 0, 3.62),
        14.67,
        "bankLow",
        "bankHigh",
        *(edge + "face" for edge in EDGES),
    )
    s.shot((-5.9, 5.10, 3.48), (-7.60, 7.70, 0.48), 4.30)
    return s


def calibrated(
    frame: Record, name: str, low: str, high: str, offset: float = 0
) -> float:
    p, a, b = (point(frame, key)[1] for key in (name, low, high))
    return 2 + 4 * (p - a) / (b - a) - offset


def decode(evidence: Record) -> dict[str, int]:
    result = {"level": round(10 * calibrated(evidence["1"], "line", "gLow", "gHigh"))}
    frame = evidence["3"]
    for edge in EDGES:
        result[edge] = round(
            10 * calibrated(frame, edge + "face", "bankLow", "bankHigh", 0.15)
        )
        if abs(result[edge] - result["level"]) <= 3:
            raise ValueError(
                f"Berm {edge} and water are unresolved to the registered lower bound."
            )
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
