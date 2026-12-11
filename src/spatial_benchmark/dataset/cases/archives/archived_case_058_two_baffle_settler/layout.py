"""Channels of a shallow industrial tank with a single spillway."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    IRON,
    RED,
    TEAL,
    VIOLET,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "two_baffle_settler"
TITLE = "Two-baffle settling tray"
QUERY = "directed_spill_sill_minimax_and_capped_wet_ports"
QUESTION = (
    "Fill the inlet slowly. Which tank-side tap openings does the water reach before "
    "it begins leaving the red overflow? Select all that apply."
)
OPTIONS = {letter: f"Tap {letter}" for letter in "ABCD"}
NAMES = (
    "nA",
    "nB",
    "nC",
    "nD",
    "st",
    "su",
    "tv",
    "tw",
    "uw",
    "ux",
    "hA",
    "hB",
    "hC",
    "hD",
    "spill",
)
BASE = dict(zip(NAMES, (3, 4, 5, 1, 4, 10, 6, 12, 4, 8, 8, 4, 4, 6, 9), strict=True))
TWIN = BASE | {"su": 6, "hA": 10}
CONTROLS = {
    "high_red_sill": (BASE | {"spill": 11}, "ABCD"),
    "b_in_first_sump": (BASE | {"nB": 1}, "ABD"),
}
POINTS = (
    (-5.6, 0),
    (-1.6, 2.48),
    (-1.6, -2.54),
    (3.37, 3.28),
    (3.37, 0),
    (3.37, -3.30),
)
EDGES = (
    (0, 1, "st"),
    (0, 2, "su"),
    (1, 3, "tv"),
    (1, 4, "tw"),
    (2, 4, "uw"),
    (2, 5, "ux"),
)
FINISH = (IRON, BLUE, TEAL, AMBER, VIOLET, RED)


def answer(s: dict[str, int]) -> str:
    water = [
        0,
        s["st"],
        s["su"],
        max(s["st"], s["tv"]),
        min(max(s["st"], s["tw"]), max(s["su"], s["uw"])),
        max(s["su"], s["ux"]),
    ]
    return "".join(k for k in "ABCD" if max(water[s["n" + k]], s["h" + k]) < s["spill"])


def compartments(s: dict[str, int]) -> Plate:
    plate = Plate("Connected settling basin from above", 17, 11)
    for left, right, label in EDGES:
        x0, y0 = POINTS[left]
        x1, y1 = POINTS[right]
        plate.strip((x0, y0), (x1, y1), IRON, width=0.74, z=0.15)
        plate.strip((x0, y0), (x1, y1), ALLOY, width=0.46, z=0.23)
        tag(plate, ((x0 + x1) / 2, (y0 + y1) / 2 + 0.34), label.upper(), size=0.31)
    for j, (x, y) in enumerate(POINTS):
        plate.rect((x, y), (2.16, 1.78), IRON, depth=0.34, z=0.18)
        plate.rect((x, y), (1.89, 1.51), FINISH[j], depth=0.12, z=0.331)
        for px in (x - 0.84, x + 0.84):
            plate.strip((px, y - 0.69), (px, y + 0.69), BLACK, width=0.09, z=0.408)
        tag(plate, (x, y), "STUVWX"[j], size=0.52, z=0.47)
    arrow(plate, (-7.50, 0), (-6.65, 0), BLUE)
    tag(plate, (-6.63, 1.16), "INLET")
    for j, letter in enumerate("ABCD"):
        n = s["n" + letter]
        x, y = POINTS[n]
        plate.disk((x + 0.59, y - 0.45), 0.20, CREAM, z=0.408)
        tag(plate, (x + 0.57, y - 0.46), letter, size=0.24, z=0.47)
        rail(
            plate,
            letter,
            -4.46,
            ((("n" + letter), n, FINISH[n]),),
            label="",
            start=-6.65 + 3.58 * j,
            pitch=0.38,
            count=5,
        )
        tag(plate, (-7.14 + 3.58 * j, -4.46), letter, size=0.31)
    return plate


def sill_bank(s: dict[str, int]) -> Plate:
    plate = Plate("Six channel sill tops from a single floor datum", 17, 11)
    for j, (_, _, label) in enumerate(EDGES):
        x = -6.15 + 2.4 * j
        pitch = 0.55
        y = -3.88
        h = s[label]
        plate.rect(
            (x, y + h * pitch / 2), (1.28, h * pitch), FINISH[j], depth=0.39, z=0.18
        )
        for tick in range(14):
            plate.strip(
                (x + 0.71, y + tick * pitch),
                (x + 0.93, y + tick * pitch),
                BLACK,
                width=0.038,
                z=0.37,
            )
        from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import (
            Axis,
        )

        axis = Axis(label, "y", y, x + 0.99, pitch, 13)
        axis.draw(plate, z=0.37)
        axis.read(plate, label, h, x + 0.45, FINISH[j], z=0.49)
        tag(plate, (x, y - 0.58), label.upper(), size=0.46)
    return plate


def caps(s: dict[str, int]) -> Plate:
    plate = Plate("Four individually capped tap mouths", 17, 10)
    for j, k in enumerate("ABCD"):
        y = 3.16 - 2.10 * j
        n = s["n" + k]
        col = FINISH[n]
        plate.rect((-4.62, y), (2.0, 1.2), col, depth=0.45, z=0.21)
        plate.disk((-4.55, y), 0.36, IRON, z=0.49)
        plate.disk((-4.55, y), 0.22, BRASS, z=0.53)
        rail(
            plate,
            k,
            y,
            (("h" + k, s["h" + k], col),),
            label="",
            start=-2.76,
            pitch=0.56,
            count=14,
        )
        tag(plate, (-6.42, y), k, size=0.56)
    return plate


def overflow(s: dict[str, int]) -> Plate:
    plate = Plate("Open red discharge weir from the common floor", 17, 11)
    x = -4.3
    h = s["spill"] * 0.48
    plate.rect((-2.9, 0), (7.75, 9.0), ALLOY, depth=0.2, z=0.14)
    plate.rect((x, -3.8 + h / 2), (4.1, h), RED, depth=0.51, z=0.29)
    plate.strip((-6.3, -3.8 + h), (-2.3, -3.8 + h), CREAM, width=0.085, z=0.59)
    arrow(plate, (-4.03, -3.55 + h), (-1.41, -3.55 + h), BLUE, z=0.63)
    rail(
        plate,
        "spill",
        -3.36,
        (("spill", s["spill"], RED),),
        label="RED CREST",
        start=0.25,
        pitch=0.44,
        count=14,
    )
    tag(plate, (-2.90, 3.52), "OPEN OVERFLOW / INLET S", size=0.51)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            compartments(worlds[v]),
            sill_bank(worlds[v]),
            caps(worlds[v]),
            overflow(worlds[v]),
            offcut("Separate tank insert with an end cap", "settler", color=TEAL),
        ],
        answer,
    )
