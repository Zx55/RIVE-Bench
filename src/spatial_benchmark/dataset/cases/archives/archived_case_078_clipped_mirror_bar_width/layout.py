"""Authored geometry for reflected bar width at a clipped mirror."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    LIGHT,
    SILVER,
    STEEL,
    TEAL,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "clipped_mirror_bar_width"
TITLE = "Reflected bar width at a clipped mirror"
QUERY = "optics_clipped_mirror_bar_width"
QUESTION = "Which bars appear wider than the eyepiece reference when seen in the installed mirror? Test one bar at a time and compare its visible reflected width. Select all that apply."
OPTIONS = {c: "Bar" + " " + c for c in "ABCD"}
BASE = {
    "eye": 2,
    "mirror0": 2,
    "mirror1": 7,
    "film": 8,
    "gauge": 3,
    "A0": 0,
    "A1": 1,
    "Ay": 10,
    "B0": 8,
    "B1": 13,
    "By": 14,
    "C0": 3,
    "C1": 6,
    "Cy": 8,
    "D0": 5,
    "D1": 6,
    "Dy": 12,
}
TWIN = BASE | {"eye": 6}
CONTROLS = {"answer_changing_fixture": (TWIN, "C")}


def answer(s: dict[str, int]) -> str:
    result = ""
    e = s["eye"]
    for c in "ABCD":
        y = s[c + "y"]
        a = max(s[c + "0"], y + e - F(e * y, s["mirror0"]))
        b = min(s[c + "1"], y + e - F(e * y, s["mirror1"]))
        if F(s["film"], y) * (b - a) > F(s["gauge"], 2):
            result += c
    return result


def plates(s: dict[str, int]) -> list[Plate]:
    eye = OpticalSurvey(
        "EYEPIECE OFFSET AND RETICLE PLANE", (-2, 13, -1, 8), y_ticks=2, theme="slate"
    )
    eye.rect((-0.6, s["eye"]), (1.2, 1.1), STEEL, height=0.22)
    eye.witness("view", (0, 2 * s["eye"]), color=BRASS, label="VIEWPOINT")
    eye.read("eye", "view", "y", 2 * s["eye"], ticks=2)
    eye.plate.measurements["eye"]["units"] //= 2
    eye.plate.measurements["eye"]["value"] //= 2
    eye.plate.measurements["eye"]["start"] //= 2
    eye.witness("film", (s["film"], 1), x="film", color=TEAL, label="RETICLE PLANE X")
    eye.rail((10, 0), (10, s["gauge"]), LIGHT, width=0.22)
    eye.witness(
        "gauge", (10, s["gauge"]), y="gauge", color=LIGHT, label="RETICLE WIDTH"
    )
    eye.text((9.2, 4.3), "WIDTH SHOWN OUTSIDE THE RAY PATH", size=0.23)

    mirror = OpticalSurvey(
        "WORKING MIRROR / DIAGONAL DATUM", (-1, 11, -1, 12), theme="clay"
    )
    m0, m1 = s["mirror0"], s["mirror1"]
    mirror.rail((m0, m0), (m1, m1), SILVER, width=0.35, flush=True)
    mirror.rail((1, 1), (10, 10), TEAL, width=0.062)
    mirror.witness("low", (m0, m0), x="mirror0", color=SILVER)
    mirror.witness("high", (m1, m1), x="mirror1", color=SILVER, label="SILVER END")
    mirror.arrow((5, 5), (4, 7), TEAL)
    mirror.text((3, 7.6), "REFLECTING FACE", size=0.29)
    mirror.text((7.8, 9.7), "Y = X REGISTER", size=0.24)

    bars = OpticalSurvey("ONE BAR MOUNTED AT A TIME", (-2, 15, 6, 17), theme="slate")
    for c, color in zip("ABCD", COLORS, strict=True):
        bars.interval(
            c,
            s[c + "0"],
            s[c + "1"],
            s[c + "y"],
            axis="x",
            color=color,
            label=c,
            flush=True,
        )
        bars.read(c + "y", c + "0", "y", s[c + "y"])
    return [
        eye.plate,
        mirror.plate,
        bars.plate,
        spare_plate(
            "SPARE POLISHED HOUSING",
            "ROUND CAP / NO REFLECTIVE REGISTER",
            fixture="housing",
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
