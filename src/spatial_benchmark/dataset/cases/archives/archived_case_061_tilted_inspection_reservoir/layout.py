"""Photo-visible constant-section tank and its indexed tilt cradle."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    TEAL,
    VIOLET,
    rail,
    tag,
)

CASE_ID = "tilted_inspection_reservoir"
TITLE = "Tilted inspection reservoir"
QUERY = "sealed_tank_free_surface_and_tap_height"
QUESTION = (
    "Tilt the sealed rectangular reservoir to its stop. Which cap centers would be "
    "underwater on the inside? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Cap {k}" for k in "ABCD"}
NAMES = ("fill", "span", "rise", *(k + "x" for k in "ABCD"), *(k + "z" for k in "ABCD"))
BASE = dict(zip(NAMES, (8, 8, 4, 0, 2, 6, 8, 3, 2, 7, 5), strict=True))
TWIN = BASE | {"fill": 11}
CONTROLS = {"opposite_cradle_rotation": (BASE | {"rise": -4}, "AB")}


def answer(s: dict[str, int]) -> str:
    w = s["span"]
    return "".join(
        k
        for k in "ABCD"
        if 2 * w * s[k + "z"] < s["fill"] * w + s["rise"] * (2 * s[k + "x"] - w)
    )


def tank(s: dict[str, int]) -> Plate:
    plate = Plate("Sealed reservoir at its horizontal rest position", 18, 11)
    y0 = -2.20
    x0 = -5.65
    pitch = 0.87
    w = s["span"] * pitch
    top = y0 + 8 * 0.72
    depth = s["fill"] * 0.36
    plate.rect((x0 + w / 2, y0 + 2.88), (w + 0.57, 6.04), IRON, depth=0.30, z=0.27)
    plate.rect((x0 + w / 2, y0 + 2.88), (w, 5.76), ALLOY, depth=0.11, z=0.41)
    plate.rect((x0 + w / 2, y0 + depth / 2), (w, depth), BLUE, depth=0.12, z=0.49)
    plate.strip((x0, y0 + depth), (x0 + w, y0 + depth), TEAL, width=0.081, z=0.60)
    for x in (x0 - 0.2, x0 + w + 0.2):
        for j in range(8):
            plate.disk((x, y0 + 0.72 * j), 0.075, BLACK, z=0.45)
    tag(plate, (x0 + w / 2, top + 0.50), "SEALED RESERVOIR", size=0.44)
    rail(
        plate,
        "height",
        -3.35,
        (("fill", s["fill"], BLUE),),
        label="START WATERLINE ½ PITCH",
        start=-1.78,
        pitch=0.61,
        count=14,
    )
    rail(
        plate,
        "length",
        -4.65,
        (("span", s["span"], IRON),),
        label="INSIDE SPAN",
        start=-2.53,
        pitch=0.79,
        count=10,
    )
    plate.rect((5.52, 1.2), (1.92, 4.0), IRON, depth=0.48, z=0.24)
    plate.disk((5.52, 2.31), 0.53, AMBER, z=0.53)
    plate.disk((5.52, 2.31), 0.30, BLACK, z=0.59)
    return plate


def tilt(s: dict[str, int]) -> Plate:
    plate = Plate(
        "Tilt cradle and a plumb registration line against the tank floor", 18, 11
    )
    x0, x1 = -5.85, 4.65
    y = (2.05, 2.05 - s["rise"] * 0.49)
    for x, h in zip((x0, x1), y, strict=True):
        plate.rect((x, (h - 2.05) / 2), (1.07, h + 2.05), IRON, depth=0.38, z=0.27)
        plate.disk((x, h), 0.29, BLACK, z=0.48)
    for off in (0.25, 1.22):
        plate.strip((x0, y[0] + off), (x1, y[1] + off), ALLOY, width=0.27, z=0.47)
    plate.strip((x0, -1.05), (x1, -1.05), BLUE, width=0.095, z=0.54)
    plate.strip((x1 + 0.8, 1.45), (x1 + 0.8, -1.45), BLACK, width=0.07, z=0.36)
    plate.disk((x1 + 0.8, -1.45), 0.31, AMBER, z=0.44)
    tag(plate, (-1.24, -1.88), "PLUMB GAUGE / RISE IN TANK FRAME", size=0.43, z=0.60)
    rail(
        plate,
        "rise",
        -3.20,
        (("rise", s["rise"], TEAL),),
        label="RIGHT RISE",
        start=0.25,
        pitch=0.78,
        count=6,
        left=5,
    )
    tag(plate, (0.25, -3.88), "0", size=0.37)
    return plate


def rim(s: dict[str, int]) -> Plate:
    plate = Plate("Axial positions of the four capped mouths", 17, 10)
    plate.rect((0.06, 0.35), (12.0, 6.6), ALLOY, depth=0.28, z=0.22)
    x0 = -4.83
    pitch = 1.14
    for j, k in enumerate("ABCD"):
        x = x0 + pitch * s[k + "x"]
        y = 2.23 - 1.21 * j
        plate.disk((x, y), 0.42, BLACK, z=0.44)
        plate.disk((x, y), 0.28, COLORS[j], z=0.48)
        plate.strip((x, y - 0.38), (x, -2.45), COLORS[j], width=0.052, z=0.39)
        tag(plate, (x + 0.52, y), k, size=0.50, z=0.48)
    rail(
        plate,
        "ax",
        -3.36,
        tuple((k + "x", s[k + "x"], COLORS[j]) for j, k in enumerate("ABCD")),
        label="RIM",
        start=x0,
        pitch=pitch,
        count=8,
    )
    return plate


def mounts(s: dict[str, int]) -> Plate:
    plate = Plate(
        "Tap mouths and attachment flanges measured above the tank floor", 17, 10
    )
    for j, k in enumerate("ABCD"):
        y = 3.16 - 2.20 * j
        col = COLORS[j]
        plate.rect((-5.10, y), (1.63, 1.43), IRON, depth=0.43, z=0.26)
        plate.disk((-5.10, y), 0.46, col, z=0.53)
        plate.disk((-5.10, y), 0.24, BLACK, z=0.58)
        tag(plate, (-6.68, y), k, size=0.55)
        rail(
            plate,
            k,
            y,
            ((k + "z", s[k + "z"], col),),
            label="HEIGHT",
            start=-2.56,
            pitch=0.79,
            count=9,
        )
    return plate


def vessel() -> Plate:
    plate = Plate("Separate curved-bottom vacuum chamber", 15, 9)
    for i in range(6):
        plate.disk((i - 2.6, 0), 1.77, TEAL, z=0.18 + 0.03 * i)
    plate.rect((0.34, 0.10), (2.75, 1.54), ALLOY, depth=0.18, z=0.41)
    for x in (-2.05, 2.51):
        plate.disk((x, 0.1), 0.48, VIOLET, z=0.48)
        plate.disk((x, 0.1), 0.32, BLACK, z=0.52)
        plate.rect((x, -1.72), (0.32, 1.60), IRON, depth=0.20, z=0.30)
    plate.strip((-3.75, 0.42), (-3.12, 0.42), CREAM, width=0.16, z=0.52)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            tank(worlds[v]),
            tilt(worlds[v]),
            rim(worlds[v]),
            mounts(worlds[v]),
            vessel(),
        ],
        answer,
    )
