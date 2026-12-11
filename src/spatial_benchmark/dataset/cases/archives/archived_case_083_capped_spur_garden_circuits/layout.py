"""Indexed working geometry and its independent photographed datums."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    AMBER,
    BLUE,
    IRON,
    TEAL,
    WOOD,
    rail,
    tag,
)

CASE_ID = "capped_spur_garden_circuits"
TITLE = "Garden circuits and the bridge path"
QUERY = CASE_ID
QUESTION = (
    "Which points lie on a closed route using only the marked paths, with no segment used twice?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Point {letter}" for letter in "ABCD"}

GROUND = ("ab", "bd", "cw", "wa")
UPPER = ("du", "uv", "vd")
FIELDS = GROUND + UPPER + ("ac",)
BASE = dict.fromkeys(FIELDS, 1)
TWIN = BASE | {"ac": 0}
CONTROLS = {
    "parked_insert": (TWIN, "D"),
    "closed_lower_return": (BASE | {"cw": 0}, "D"),
    "closed_upper_return": (BASE | {"uv": 0}, "AC"),
}
EDGES = {field: field.upper() for field in FIELDS}
POINTS = {
    "A": (-5.4, -0.55),
    "B": (2.7, 2.08),
    "C": (-6.1, -3.52),
    "D": (2.32, -0.95),
    "U": (-0.25, 3.0),
    "V": (6.2, 2.83),
    "W": (-2.43, -3.38),
}


def answer(state: dict[str, int]) -> str:
    pairs = [pair for k, pair in EDGES.items() if state[k]]
    arcs = pairs + [b + a for a, b in pairs]
    result = []
    for x in "ABCD":
        neighbors = [v for u, v in arcs if u == x]
        for n in neighbors:
            seen = {n}
            for _ in POINTS:
                seen.update(b for a, b in arcs if a in seen and x not in a + b)
            if any(a in seen and a != n for a in neighbors):
                result.append(x)
                break
    return "".join(result)


def layers(state: dict[str, int], raised: bool) -> Plate:
    plate = Plate(
        "Raised circuit and overpass section" if raised else "Ground paths and stair",
        18,
        13,
    )
    tag(plate, (0, 5.6), "RAISED DECK" if raised else "GROUND PATHS", size=0.53)
    fields = UPPER if raised else GROUND
    letters = "DUV" if raised else "ABCDW"
    col = BLUE if raised else TEAL
    if raised and state["ab"]:
        plate.strip(POINTS["A"], POINTS["B"], TEAL, width=0.34, z=0.22)
        tag(plate, (-3.60, 0.97), "GROUND BELOW", size=0.29)
    for i, key in enumerate(fields):
        a, b = EDGES[key]
        p, q = POINTS[a], POINTS[b]
        if state[key]:
            plate.strip(p, q, IRON, width=0.88, z=0.26)
            plate.strip(p, q, col, width=0.56, z=0.34)
        rail(
            plate,
            key,
            -5.18,
            ((key, state[key], col),),
            label=f"{a}—{b}",
            start=-6.6 + 4.4 * i,
            pitch=0.79,
            count=2,
        )
    for a in letters:
        x, y = POINTS[a]
        plate.disk((x, y), 0.38, col if a not in "BD" else AMBER, z=0.40)
        tag(plate, (x + 0.26, y + 0.59), a, size=0.42)
    for tick in range(4):
        y = -1.64 + 0.14 * tick
        plate.strip((2.04, y), (2.61, y), IRON, width=0.079, z=0.41)
    tag(plate, (3.68, -1.49), "STAIR AT D", size=0.31)
    if raised:
        tag(plate, (3.27, 2.02), "B ON GROUND", size=0.26)
        plate.rect((-3.4, -2.84), (6.6, 2.68), WOOD, depth=0.14, z=0.22)
        plate.strip((-6.25, -3.63), (-0.58, -3.63), TEAL, width=0.42, z=0.38)
        plate.strip((-5.5, -2.52), (-1.25, -2.52), BLUE, width=0.46, z=0.41)
        plate.rect((-5.36, -2.95), (0.17, 0.74), IRON, depth=0.21, z=0.40)
        plate.rect((-1.38, -2.95), (0.17, 0.74), IRON, depth=0.21, z=0.40)
        tag(plate, (-3.42, -2.05), "CROSSING SECTION", size=0.30)
        tag(plate, (-3.43, -3.10), "NO STAIR HERE", size=0.30)
    else:
        for site in ((-5.50, -1.08), (-6.0, -2.97)):
            plate.disk(site, 0.15, AMBER, z=0.39)
        tag(plate, (-6.98, -1.88), "INSERT BAY", size=0.30)
    return plate


def bridge(state: dict[str, int]) -> Plate:
    plate = Plate("Actual keyed A–C insert and its parked detent", 17, 10)
    tag(plate, (0, 4.1), "KEYED BRIDGE INSERT", size=0.54)
    plate.rect((-5.25, 0.55), (4.0, 3.0), TEAL, depth=0.22, z=0.30)
    plate.rect((5.25, 0.55), (4.0, 3.0), TEAL, depth=0.22, z=0.30)
    for x in (-3.49, 3.49):
        plate.disk((x, 0.55), 0.21, AMBER, z=0.47)
    if state["ac"]:
        plate.rect((0.0, 0.55), (6.65, 1.35), WOOD, depth=0.22, z=0.32)
    else:
        plate.rect((-4.89, 0.43), (1.35, 6.65), WOOD, depth=0.22, z=0.32)
    tag(plate, (-5.24, 2.55), "A", size=0.45)
    tag(plate, (5.24, 2.55), "C", size=0.45)
    rail(
        plate,
        "ac",
        -3.18,
        (("ac", state["ac"], AMBER),),
        label="",
        start=-2.2,
        pitch=2.2,
        count=2,
    )
    tag(plate, (-2.2, -3.95), "PARKED", size=0.32)
    tag(plate, (0, -3.95), "SEATED", size=0.32)
    return plate


def spare_bridge() -> Plate:
    plate = Plate("Square-key repair plank on its maintenance trestles", 17, 10)
    tag(plate, (0, 4.08), "SPARE SHORT BRIDGE PANEL", size=0.47)
    for x in (-3.0, 3.0):
        plate.rect((x, 0.42), (0.57, 3.62), IRON, depth=0.35, z=0.30)
        for y in (-0.9, 1.71):
            plate.disk((x, y), 0.26, AMBER, z=0.50)
    for y in (-0.25, 0.40, 1.05):
        plate.strip((-4.6, y), (4.6, y), WOOD, width=0.54, z=0.57)
    for x in (-4.72, 4.72):
        plate.rect((x, 0.40), (0.56, 1.83), IRON, depth=0.26, z=0.68)
        plate.rect((x, 0.40), (0.28, 0.32), AMBER, depth=0.25, z=0.81)
    tag(plate, (0, -2.54), "SQUARE KEYS / ON TRESTLES", size=0.36)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            layers(worlds[v], False),
            layers(worlds[v], True),
            bridge(worlds[v]),
            spare_bridge(),
        ],
        answer,
    )
