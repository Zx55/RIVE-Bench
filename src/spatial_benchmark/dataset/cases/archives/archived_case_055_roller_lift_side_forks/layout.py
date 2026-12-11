"""Rope-supported crosshead, opposed rocker and fixed fork gauges."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    IRON,
    RED,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "roller_lift_side_forks"
TITLE = "Roller lift and side forks"
QUERY = "dual_lip_roller_and_opposed_rocker_clearance"
QUESTION = (
    "Haul the rope end to its stop. Which forks can then enter below both lips "
    "without touching them? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Fork {letter}" for letter in "ABCD"}
NAMES = (
    "travel",
    "spans",
    "orange",
    "blue",
    "long",
    "short",
    *(f"{letter}{side}" for letter in "ABCD" for side in "ob"),
)
BASE = dict(zip(NAMES, (8, 2, 3, 8, 2, 1, 5, 4, 5, 7, 6, 4, 3, 5), strict=True))
TWIN = BASE | {"Bb": 5, "Db": 7}
CONTROLS = {"short_b_prong": (BASE | {"Bb": 5}, "ABCD")}


def answer(s: dict[str, int]) -> str:
    lift = s["travel"] // s["spans"]
    orange = s["orange"] + lift
    blue = s["blue"] - lift * s["short"] // s["long"]
    return "".join(
        letter
        for letter in "ABCD"
        if s[letter + "o"] < orange and s[letter + "b"] < blue
    )


def pulley(s: dict[str, int]) -> Plate:
    plate = Plate("Moving pulley and anchored rope spans", 16, 10)
    plate.rect((-2.55, 3.9), (7.8, 0.52), IRON, depth=0.30, z=0.18)
    plate.disk((-4.55, 0.42), 0.72, IRON, z=0.23)
    plate.disk((-4.55, 0.42), 0.24, BRASS, z=0.31)
    plate.disk((-2.28, 2.98), 0.41, IRON, z=0.23)
    plate.disk((-2.28, 2.98), 0.14, BRASS, z=0.31)
    route = [
        (-5.22, 3.75),
        (-5.22, 0.42),
        (-5.08, -0.09),
        (-4.55, -0.25),
        (-4.0, -0.04),
        (-3.88, 0.42),
        (-3.88, 2.40),
        (-2.70, 2.98),
        (-2.28, 3.36),
        (5.9, 3.36),
    ]
    for a, b in zip(route, route[1:]):
        plate.strip(a, b, CREAM, width=0.105, z=0.287)
    plate.rect((-4.55, -0.53), (0.26, 0.54), RED, depth=0.26, z=0.28)
    plate.rect((-4.55, -0.95), (2.8, 0.26), RED, depth=0.23, z=0.28)
    for x in [-5.22, -3.88]:
        arrow(plate, (x + 0.36, 0.60), (x + 0.36, 1.57), BLUE)
    arrow(plate, (2.05, 3.36), (5.88, 3.36), BLUE)
    tag(plate, (5.65, 3.91), "FREE TAIL")
    tag(plate, (-5.35, 4.32), "FIXED")
    rail(
        plate,
        "travel",
        -1.86,
        (("travel", s["travel"], BLUE),),
        label="TAIL TRAVEL",
        start=-2.85,
    )
    rail(
        plate,
        "span",
        -3.45,
        (("spans", s["spans"], RED),),
        label="LIVE SPANS",
        start=-2.85,
        count=4,
    )
    return plate


def rocker(s: dict[str, int]) -> Plate:
    plate = Plate("Opposed rocker and starting underside levels", 15, 10)
    fulcrum = (-1.2, 2.70)
    left = (fulcrum[0] - 1.35 * s["long"], 2.70)
    right = (fulcrum[0] + 1.35 * s["short"], 2.70)
    plate.strip(left, right, ALLOY, width=0.43, z=0.21)
    plate.disk(fulcrum, 0.25, BLACK, z=0.31)
    for point, color, direction in ((left, RED, 1), (right, BLUE, -1)):
        x, y = point
        plate.disk(point, 0.185, color, z=0.30)
        arrow(
            plate,
            (x + 0.37, y + 0.23 * direction),
            (x + 0.37, y + 0.85 * direction),
            color,
        )
        plate.strip((x, y), (x, y - 0.78), color, width=0.15, z=0.236)
    for iy, (field, color, label) in enumerate(
        (
            ("long", RED, "ORANGE ARM"),
            ("short", BLUE, "BLUE ARM"),
            ("orange", RED, "ORANGE START"),
            ("blue", BLUE, "BLUE START"),
        )
    ):
        rail(
            plate,
            field,
            1.34 - 1.53 * iy,
            ((field, s[field], color),),
            label=label,
            start=-2.9,
            count=10,
        )
    return plate


def forks(s: dict[str, int]) -> Plate:
    plate = Plate("Four paired fork-tip gauges", 16, 10)
    for j, letter in enumerate("ABCD"):
        y = 3.60 - 2.23 * j
        tag(plate, (-6.48, y), letter, size=0.56)
        plate.rect((-4.63, y), (1.2, 1.35), ALLOY, depth=0.29, z=0.18)
        for side, paint, delta in (("o", RED, -0.20), ("b", BLUE, 0.20)):
            end = -4.04 + s[letter + side] * 0.88
            plate.strip((-4.10, y + delta), (end, y + delta), paint, width=0.24, z=0.30)
        rail(
            plate,
            letter,
            y - 0.66,
            (
                (letter + "o", s[letter + "o"], RED),
                (letter + "b", s[letter + "b"], BLUE),
            ),
            label="",
            start=-4.04,
            pitch=0.88,
            count=10,
        )
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            pulley(worlds[v]),
            rocker(worlds[v]),
            forks(worlds[v]),
            offcut("Independent bolted idler at the roof beam", "rope", color=RED),
        ],
        answer,
    )
