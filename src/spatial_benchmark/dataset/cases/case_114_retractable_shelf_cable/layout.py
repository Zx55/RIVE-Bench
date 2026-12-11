"""Extension shelf with finite patch cords and a protected socket recess."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    TEAL,
    WOOD,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "retractable_shelf_cable"
TITLE = "Retractable shelf cable"
QUERY = "same_socket_reach_across_unequal_moving_guide_spans"
QUESTION = (
    "Pull the shelf to its stop. Which cords can still plug in with slack while "
    "following the shown guides? Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Cord {k}" for k in "ABCD"}
NAMES = (
    *"ABCD",
    "left",
    "right",
    "stop",
    *(k + "tail" for k in "ABCD"),
    "across",
    "down",
    "seat",
)
BASE = dict(zip(NAMES, (0, 1, 0, 1, 1, 2, 3, 9, 10, 11, 15, 2, 2, 1), strict=True))
TWIN = BASE | {"across": 4}
CONTROLS = {
    "short_detour": (BASE | {"across": 0}, "ABCD"),
    "a_takes_right": (BASE | {"A": 1}, "CD"),
}


def answer(s: dict[str, int]) -> str:
    fixed = sum(s[name] for name in ("across", "down", "seat"))
    return "".join(
        k
        for k in "ABCD"
        if (s["left"] if s[k] == 0 else s["right"]) * s["stop"] + fixed < s[k + "tail"]
    )


def routing(s: dict[str, int]) -> Plate:
    plate = Plate("Cords in the two rear cabinet guides", 17, 10)
    plate.rect((0.0, 0.2), (13.7, 6.45), WOOD, depth=0.50, z=0.22)
    for x, color in ((-4.49, BLUE), (4.05, RED)):
        plate.rect((x, 1.86), (1.54, 1.09), IRON, depth=0.37, z=0.40)
        plate.rect((x, 1.86), (0.48, 0.72), color, depth=0.13, z=0.61)
        tag(plate, (x, 2.94), "LEFT" if x < 0 else "RIGHT", size=0.49, z=0.57)
    for i, k in enumerate("ABCD"):
        x = -3.65 + 2.22 * i
        color = COLORS[i]
        xgoal = -4.49 if s[k] == 0 else 4.05
        ybend = -1.73 + 0.47 * i
        points = (
            (x, -2.62),
            (x, ybend),
            (xgoal + 0.23 * (i % 2), ybend),
            (xgoal + 0.23 * (i % 2), 1.86),
        )
        for a, b in zip(points, points[1:]):
            plate.strip(a, b, color, width=0.125, z=0.525 + 0.045 * i)
        tag(plate, (x, -3.03), k, size=0.47, z=0.52)
        rail(
            plate,
            k,
            -4.10,
            ((k, s[k], color),),
            label="",
            start=-6.05 + 3.63 * i,
            pitch=1.24,
            count=1,
        )
        tag(plate, (-6.73 + 3.63 * i, -4.09), k, size=0.33)
    return plate


def guides(s: dict[str, int]) -> Plate:
    plate = Plate("Frame-to-shelf spans with both rear guide brackets visible", 17, 11)
    for i, (side, color) in enumerate((("left", BLUE), ("right", RED))):
        y = 2.24 - 4.25 * i
        plate.rect((-4.94, y), (2.99, 1.72), IRON, depth=0.42, z=0.24)
        plate.rect((4.66, y), (2.54, 1.72), ALLOY, depth=0.50, z=0.23)
        tag(plate, (-4.94, y + 0.36), "FRAME", size=0.34, z=0.51)
        tag(plate, (4.65, y + 0.37), "SHELF", size=0.34, z=0.54)
        for p in range(s[side]):
            offset = -0.52 + 0.44 * p
            plate.strip(
                (-3.93, y + offset), (4.01, y + offset), color, width=0.11, z=0.52
            )
            plate.disk((4.02, y + offset), 0.18, BLACK, z=0.56)
        arrow(plate, (4.52, y + 1.23), (6.24, y + 1.23), TEAL)
        rail(
            plate,
            side,
            y - 1.36,
            ((side, s[side], color),),
            label=side.upper() + " SPANS",
            start=-2.75,
            count=4,
        )
    return plate


def tails(s: dict[str, int]) -> Plate:
    plate = Plate("Common-datum free tail rack and shelf stop ruler", 18, 11)
    rail(
        plate,
        "stop",
        4.12,
        (("stop", s["stop"], TEAL),),
        label="SHELF TRAVEL",
        start=-4.1,
        pitch=0.70,
        count=15,
    )
    for i, k in enumerate("ABCD"):
        y = 2.23 - 2.0 * i
        color = COLORS[i]
        key = k + "tail"
        plate.strip(
            (-4.10, y + 0.54),
            (-4.10 + 0.70 * s[key], y + 0.54),
            color,
            width=0.13,
            z=0.28,
        )
        plate.rect((-4.53, y + 0.54), (0.77, 0.39), IRON, depth=0.22, z=0.22)
        rail(
            plate,
            key,
            y,
            ((key, s[key], color),),
            label=k,
            start=-4.10,
            pitch=0.70,
            count=16,
        )
    return plate


def socket(s: dict[str, int]) -> Plate:
    plate = Plate("The front socket can only be reached under its wire guard", 17, 11)
    start = (-5.30, 2.92)
    pitch = 1.13
    first = (start[0] + pitch * s["across"], start[1])
    second = (first[0], first[1] - pitch * s["down"])
    third = (second[0] + pitch * s["seat"], second[1])
    plate.rect((-2.08, 1.6), (9.4, 3.95), WOOD, depth=0.22, z=0.21)
    for a, b in zip((start, first, second), (first, second, third), strict=True):
        plate.strip(a, b, IRON, width=0.56, z=0.37)
        plate.strip(a, b, CREAM, width=0.11, z=0.38)
    plate.rect((third[0] + 0.10, third[1]), (0.37, 0.47), BLACK, depth=0.20, z=0.43)
    for j, (field, name) in enumerate(
        (("across", "ACROSS"), ("down", "DOWN"), ("seat", "SEAT"))
    ):
        rail(
            plate,
            field,
            -1.33 - 1.35 * j,
            ((field, s[field], TEAL),),
            label=name,
            start=-3.45,
            count=7,
        )
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            routing(worlds[v]),
            guides(worlds[v]),
            tails(worlds[v]),
            socket(worlds[v]),
            offcut(
                "Unkeyed round cable connector on its own storage track",
                "patch_cord",
                color=TEAL,
            ),
        ],
        answer,
    )
