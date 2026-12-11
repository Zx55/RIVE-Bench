"""Authored geometry for raised display shadows."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    LIGHT,
    SHADOW,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    horizontal_candidates,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "raised_awning_shadow"
TITLE = "Raised display shadows"
QUERY = "optics_raised_awning_shadow"
QUESTION = "Which strips are fully in shadow on the fitted display? Use parallel light and the awning that spans all four rows. Select all that apply."
OPTIONS = {c: "Strip" + " " + c for c in "ABCD"}
BASE = {
    "peg_h": 2,
    "peg_run": 4,
    "floor0": 14,
    "floor1": 30,
    "display_z": 2,
    "A0": 7,
    "A1": 8,
    "B0": 12,
    "B1": 14,
    "C0": 19,
    "C1": 25,
    "D0": 17,
    "D1": 19,
    "display_x0": 10,
    "display_x1": 26,
    "display_end_z": 4,
}
TWIN = BASE | {"display_end_z": 2}
CONTROLS = {
    "level_deck": (TWIN, "BCD"),
    "other_light_calibration": (BASE | {"peg_run": 8}, "B"),
    "shorter_floor_shadow": (BASE | {"floor1": 24}, "B"),
    "shorter_strip_C": (BASE | {"C1": 22}, "BCD"),
    "center_only": (BASE | {"C0": 22, "C1": 22}, "BCD"),
}


def display_height(s: dict[str, int], x: int) -> F:
    span = s["display_x1"] - s["display_x0"]
    slope = F(s["display_end_z"] - s["display_z"], span)
    return s["display_z"] + slope * (x - s["display_x0"])


def answer(s: dict[str, int]) -> str:
    run = F(s["peg_run"], s["peg_h"])
    return "".join(
        c
        for c in "ABCD"
        if all(
            s["floor0"] < x + run * display_height(s, x) < s["floor1"]
            for x in (s[c + "0"], s[c + "1"])
        )
    )


def plates(s: dict[str, int]) -> list[Plate]:
    cal = OpticalSurvey("PARALLEL LIGHT / TEST POST", (-1, 10, -1, 4), theme="slate")
    cal.rail((0, 0), (0, s["peg_h"]), TEAL, width=0.3)
    cal.rail((0, s["peg_h"]), (s["peg_run"], 0), LIGHT, width=0.09)
    cal.rail((0, 0), (s["peg_run"], 0), SHADOW, width=0.35)
    cal.witness("peg", (0, s["peg_h"]), y="peg_h", label="POST TOP", color=BRASS)
    cal.witness("tip", (s["peg_run"], 0), x="peg_run", label="SHADOW EDGE")
    cal.text((0.1, -0.6), "POST / RUN ZERO", size=0.25)
    ground = OpticalSurvey(
        "AWNING SHADOW / FLOOR WITNESS", (5, 34, -1, 5), theme="clay"
    )
    ground.rect((19.5, 1.9), (28, 3.3), WOOD, height=0.09)
    ground.interval(
        "floor",
        s["floor0"],
        s["floor1"],
        1,
        axis="x",
        color=SHADOW,
        label="RECORDED FLOOR SHADOW",
    )
    ground.text((21, 3.7), "LOWER RECEIVER BOARD")
    elev = OpticalSurvey(
        "FITTED DISPLAY / ELEVATION ALONG X", (5, 29, -2, 7), theme="slate"
    )
    elev.rail((6, 0), (28, 0), STEEL, width=0.24)
    elev.rail(
        (6, float(display_height(s, 6))),
        (28, float(display_height(s, 28))),
        TEAL,
        width=0.31,
    )
    for pin, x_key, z_key in (
        ("PIVOT", "display_x0", "display_z"),
        ("STRUT", "display_x1", "display_end_z"),
    ):
        x, h = s[x_key], s[z_key]
        elev.rail((x, 0), (x, h), WOOD, width=0.25)
        elev.rect((x, 0), (1.06, 0.26), STEEL, height=0.17)
        elev.witness(pin, (x, h), x=x_key, y=z_key, label=pin, color=BRASS, z=0.91)
    strips = horizontal_candidates(
        s, title="DISPLAY TOP / STRIPS", bounds=(5, 28, 0, 8)
    )
    return [
        cal.plate,
        ground.plate,
        elev.plate,
        strips,
        spare_plate("UNMOUNTED SPARE COVER", "CHALKED FITTING MODEL"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
