"""Indexed working geometry and separate photographed registration views."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    AMBER,
    BLUE,
    IRON,
    RED,
    TEAL,
    arrow,
    offcut,
    rail,
    tag,
)

CASE_ID = "first_blue_single_red_strike"
TITLE = "First blue with one red strike"
QUERY = CASE_ID
QUESTION = (
    "In which setups does the first blue strike happen after exactly one red strike and before the handle stops?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Setup {letter}" for letter in "ABCD"}

FIELDS = (
    "red_rate",
    "blue_rate",
    "reverse",
    "stop",
    *(a + c for a in "ABCD" for c in "rb"),
)
BASE = dict(zip(FIELDS, (2, 1, 1, 17, 4, 3, 8, 5, 10, 8, 2, 9), strict=True))
TWIN = BASE | {"reverse": 0}
CONTROLS = {
    "positive_blue_gear": (TWIN, "BC"),
    "extended_stop": (BASE | {"stop": 20}, "BD"),
    "later_red_register_at_a": (BASE | {"Ar": 8}, "AB"),
}


def answer(s: dict[str, int]) -> str:
    out = []
    for a in "ABCD":
        r = 12 - s[a + "r"]
        b = s[a + "b"] if s["reverse"] and s[a + "b"] != 0 else 12 - s[a + "b"]
        pos = b * s["red_rate"]
        t = r * s["blue_rate"]
        if t < pos <= t + 12 * s["blue_rate"] and 2 * b < s["stop"] * s["blue_rate"]:
            out.append(a)
    return "".join(out)


def governor(s: dict[str, int]) -> Plate:
    plate = Plate("Working pair of sampled indexed shafts", 19, 14)
    tag(plate, (0, 5.87), "COMMON INPUT / ONE PITCH ADVANCE", size=0.50)
    for i, (field, c) in enumerate((("red_rate", RED), ("blue_rate", BLUE))):
        x = -5.3 + i * 9.9
        plate.disk((x, 2.4), 1.8, IRON, z=0.23)
        plate.disk((x, 2.4), 0.25, BRASS, z=0.37)
        sign = -1 if i == 1 and s["reverse"] else 1

        def pos(idx: int) -> tuple[float, float]:
            t = idx * pi / 6
            return x + 1.52 * cos(t), 2.4 + 1.52 * sin(t)

        for j in range(12):
            q = pos(j)
            plate.disk(q, 0.085, CREAM, z=0.36)
        plate.disk(pos(0), 0.19, AMBER, z=0.48)
        plate.disk(pos(sign * s[field]), 0.21, c, z=0.51)
        arrow(plate, pos(0), pos(sign * s[field]), c, width=0.10, z=0.42)
        rail(
            plate,
            field,
            -0.52,
            ((field, s[field], c),),
            label="",
            start=x - 1.88,
            pitch=0.94,
            count=4,
        )
        tag(plate, (x, 4.52), "RED SHAFT" if i == 0 else "BLUE SHAFT", size=0.32)
    rail(
        plate,
        "reverse",
        -3.45,
        (("reverse", s["reverse"], BLUE),),
        label="",
        start=-2.1,
        pitch=2.1,
        count=3,
    )
    tag(plate, (-2.1, -4.24), "SAME SENSE", size=0.32)
    tag(plate, (0.95, -4.24), "OPPOSITE SENSE", size=0.32)
    return plate


def initial(s: dict[str, int]) -> Plate:
    plate = Plate("Observed starting phase rows on the installed rings", 20, 16)
    tag(plate, (0, 6.82), "UNWRAPPED STARTING PHASE RINGS", size=0.50)
    for i, a in enumerate("ABCD"):
        y = 5.25 - 3.34 * i
        for j, (kind, col) in enumerate((("r", RED), ("b", BLUE))):
            y0 = y - 1.30 * j
            field = a + kind
            rail(
                plate,
                field,
                y0,
                ((field, s[field], col),),
                label="",
                start=-5.0,
                pitch=0.88,
                count=12,
            )
            tag(plate, (-7.23, y0), a + (" RED" if j == 0 else " BLUE"), size=0.29)
    tag(plate, (0, -6.35), "FIXED STRIKERS AT EACH ZERO / TWELVE", size=0.27)
    return plate


def terminal(s: dict[str, int]) -> Plate:
    plate = Plate("The actual common handle cutoff", 17, 10)
    tag(plate, (0, 4.0), "KEYED DRIVE STOP", size=0.58)
    rail(
        plate,
        "stop",
        0.02,
        (("stop", s["stop"], TEAL),),
        label="",
        start=-5.2,
        pitch=0.58,
        count=22,
    )
    x = -5.2 + 0.58 * s["stop"]
    plate.rect((x, 0.94), (0.66, 0.58), BRASS, depth=0.20, z=0.42)
    tag(plate, (x, 1.64), "HARD STOP", size=0.35)
    tag(plate, (-5.2, -0.94), "ZERO", size=0.34)
    tag(plate, (0.90, -1.78), "INPUT SCALE IN HALF PITCHES", size=0.32)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            governor(worlds[v]),
            initial(worlds[v]),
            terminal(worlds[v]),
            offcut(
                "Uncoupled gear housing with unmatched keys", "gear_cover", color=BLUE
            ),
        ],
        answer,
    )
