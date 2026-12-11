"""Stationary slit and mounted moving tips at different registered depths."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    IRON,
    TEAL,
    WOOD,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "sliding_inspection_slit"
TITLE = "Sliding inspection slit"
QUERY = CASE_ID
QUESTION = (
    "Slide each lettered tray from START to STOP while looking through the fixed slit "
    "from the marked eye position. On which trays do both pin tips become visible at "
    "the same time? Select all that apply. One or more may be correct."
)
OPTIONS = {a: f"Tray {a}" for a in "ABCD"}
FIELDS = (
    "screen",
    "low",
    "high",
    "near",
    "far",
    "travel",
    *(a + k for a in "ABCD" for k in "nf"),
)
BASE = dict(zip(FIELDS, (2, 0, 4, 4, 6, 10, 9, 17, 5, 19, 11, 15, 1, 10), strict=True))
TWIN = BASE | {"travel": 2}
CONTROLS = {
    "short_stroke": (TWIN, "C"),
    "long_stroke": (BASE | {"travel": 13}, "ACD"),
    "wider_opening": (BASE | {"high": 6}, "ABC"),
}


def answer(state: dict[str, int]) -> str:
    result = ""
    d = state["screen"]
    for a in "ABCD":
        limits = [
            (
                state["low"] * state[depth] - d * (state[a + k] - 12),
                state["high"] * state[depth] - d * (state[a + k] - 12),
            )
            for depth, k in (("near", "n"), ("far", "f"))
        ]
        if max(0, *(pair[0] for pair in limits)) < min(
            d * state["travel"], *(pair[1] for pair in limits)
        ):
            result += a
    return result


def sight_slot(state: dict[str, int]) -> Plate:
    plate = Plate("Keyed view station with horizontal slit", 16, 11)
    tag(plate, (0, 4.57), "INSPECTION VIEW / SAME PIN HEIGHT", size=0.46)
    plate.rect((0, 0.0), (12.1, 7.2), WOOD, depth=0.24, z=0.20)
    px = Axis("depth", "x", -4.0, -3.32, 0.84, 8)
    ty = Axis("lateral", "y", -1.66, -5.06, 0.84, 6)
    px.draw(plate, z=0.43)
    ty.draw(plate, z=0.43)
    tag(plate, (2.8, -3.82), "DEPTH", size=0.34, z=0.57)
    tag(plate, (-5.51, 0.88), "ACROSS", size=0.29, z=0.57)
    bx = px.point(state["screen"])[0]
    yl = ty.point(state["low"])[1]
    yh = ty.point(state["high"])[1]
    for y1, y2 in ((-2.93, yl), (yh, 3.0)):
        plate.rect((bx, (y1 + y2) / 2), (0.45, y2 - y1), IRON, depth=0.47, z=0.46)
    px.read(plate, "screen", state["screen"], 2.77, BRASS, z=0.76)
    for name, c in (("low", TEAL), ("high", AMBER)):
        ty.read(plate, name, state[name], bx, c, z=0.78)
    plate.disk((px.start, ty.start), 0.46, BLACK, z=0.48)
    plate.disk((px.start, ty.start), 0.27, CREAM, z=0.52)
    tag(plate, (px.start - 0.2, ty.start + 0.73), "EYE", size=0.37, z=0.59)
    return plate


def trays(state: dict[str, int]) -> Plate:
    plate = Plate("Lettered tip pairs in identical keyed starting mounts", 18, 16)
    tag(plate, (0.05, 7.02), "TRAY START FIXTURES / COMMON DATUM", size=0.46)
    for j, (field, col) in enumerate((("near", TEAL), ("far", AMBER))):
        rail(
            plate,
            "depth" + field,
            5.63 - j * 1.14,
            ((field, state[field], col),),
            label=field.upper() + " DEPTH",
            start=-3.30,
            pitch=0.80,
            count=8,
        )
    origin = -5.98
    pitch = 0.59
    for i, a in enumerate("ABCD"):
        y = 3.56 - 2.63 * i
        plate.rect((0.5, y - 0.22), (14.4, 2.25), ALLOY, depth=0.22, z=0.17)
        tag(plate, (-7.49, y - 0.30), a, size=0.52)
        rail(
            plate,
            "initial" + a,
            y,
            ((a + "n", state[a + "n"], TEAL), (a + "f", state[a + "f"], AMBER)),
            label="",
            start=origin,
            pitch=pitch,
            count=20,
        )
        for mark in (-8, -4, 0, 4, 8):
            tag(
                plate,
                (origin + (mark + 12) * pitch, y - 0.64),
                str(mark),
                size=0.22,
                z=0.46,
            )
        for j, k in enumerate("nf"):
            bx = origin + state[a + k] * pitch
            plate.disk((bx, y + 0.11 + 0.22 * j), 0.17, BLACK, z=0.34)
            plate.stud(
                a + k,
                (bx, y + 0.11 + 0.22 * j),
                TEAL if j == 0 else AMBER,
                radius=0.103,
                z=0.49,
            )
    return plate


def slide_limit(state: dict[str, int]) -> Plate:
    plate = Plate("Keyed slide axis and physical end stop", 16, 9)
    plate.rect((0, 0), (12.9, 4.3), WOOD, depth=0.27, z=0.17)
    tag(plate, (0, 2.8), "WORKING TRAY GUIDE", size=0.50)
    rail(
        plate,
        "stroke",
        0,
        (("travel", state["travel"], TEAL),),
        label="",
        start=-5.2,
        pitch=0.79,
        count=13,
    )
    tag(plate, (-5.2, -0.94), "START", size=0.33, z=0.48)
    x = -5.2 + 0.79 * state["travel"]
    plate.rect((x, 0.61), (0.60, 0.47), AMBER, depth=0.22, z=0.37)
    tag(plate, (x, 1.28), "STOP", size=0.33, z=0.48)
    arrow(plate, (-5.0, -1.31), (-2.83, -1.31), BRASS, z=0.44)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda name: [
            sight_slot(worlds[name]),
            trays(worlds[name]),
            slide_limit(worlds[name]),
            offcut(
                "Closed spare cassette from the neighboring station",
                "trolley",
                color=TEAL,
            ),
        ],
        answer,
    )
