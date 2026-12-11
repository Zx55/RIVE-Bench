"""Survey views of two nonnested shadows on a shared floor."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    RUST,
    SHADOW,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "two_lamp_yard"
TITLE = "Two-lamp yard"
QUERY = "optics_two_lamp_yard"
QUESTION = "With both point emitters on, which mats receive no direct light at any point? Both emitters are at the same height. Treat the opaque screen as thin. Select all that apply."
OPTIONS = {c: f"Mat {c}" for c in "ABCD"}

# Lateral coordinates use half-unit ticks. Other coordinates use whole units.
BASE = {
    "first_x": 0,
    "first_y": -10,
    "second_x": 0,
    "second_y": 10,
    "post": 6,
    "post_h": 4,
    "shadow": 9,
    "screen": 20,
    "screen_h": 2,
    "screen_lo": -4,
    "screen_hi": 4,
    "Ax0": 22,
    "Ax1": 23,
    "A0": -5,
    "A1": -4,
    "Bx0": 21,
    "Bx1": 22,
    "B0": -2,
    "B1": -1,
    "Cx0": 25,
    "Cx1": 26,
    "C0": 0,
    "C1": 1,
    "Dx0": 22,
    "Dx1": 23,
    "D0": 4,
    "D1": 5,
}
TWIN = BASE | {"shadow": 14}
CONTROLS = {
    "longer_calibration_shadow": (TWIN, "BC"),
    "screen_farther_down_yard": (BASE | {"screen": 23}, "C"),
    "mat_c_on_nearer_row": (BASE | {"Cx0": 21, "Cx1": 22}, "BC"),
}


def lamp_shadow(s: dict[str, int], lamp: str) -> str:
    """The screen coordinates attain their extrema over each mat at corners."""
    height = Fraction(
        (s["shadow"] - s["first_x"]) * s["post_h"], s["shadow"] - s["post"]
    )
    lx, ly = s[lamp + "_x"], s[lamp + "_y"]
    covered = []
    for c in "ABCD":
        crosses = []
        for x in (s[c + "x0"], s[c + "x1"]):
            t = Fraction(s["screen"] - lx, x - lx)
            for y in (s[c + "0"], s[c + "1"]):
                across = ly + t * (y - ly)
                z = height * (1 - t)
                crosses.append(
                    0 < t < 1
                    and 0 < z < s["screen_h"]
                    and s["screen_lo"] < across < s["screen_hi"]
                )
        if all(crosses):
            covered.append(c)
    return "".join(covered)


def answer(s: dict[str, int]) -> str:
    first = lamp_shadow(s, "first")
    second = lamp_shadow(s, "second")
    return "".join(c for c in first if c in second)


def section(s: dict[str, int]) -> OpticalSurvey:
    survey = OpticalSurvey("TRIAL LAMP SECTION / X-Z", (-1, 16, -1, 7), theme="slate")
    x, post, tip = s["first_x"], s["post"], s["shadow"]
    survey.rail((x, 0), (15, 0), STEEL)
    survey.rail((x, 0), (x, 4), LIGHT, width=0.07)
    survey.rail((post, 0), (post, s["post_h"]), TEAL, width=0.23)
    survey.rail((post, 0), (tip, 0), SHADOW, width=0.23, flush=True)
    survey.rail((post, s["post_h"]), (tip, 0), LIGHT, width=0.06)
    survey.witness(
        "post_top",
        (post, s["post_h"]),
        x="post",
        y="post_h",
        color=BRASS,
        label="POST TOP",
    )
    survey.witness("shadow_edge", (tip, 0), x="shadow", label="SHADOW END")
    survey.text((2.3, 4.45), "TRIAL PLUMB LINE", size=0.24)

    gauge_x = 13
    survey.rail((gauge_x, 0), (gauge_x, s["screen_h"]), STEEL, width=0.31)
    survey.witness(
        "height_gauge",
        (gauge_x, s["screen_h"]),
        y="screen_h",
        color=TEAL,
    )
    survey.text((11.6, 5.35), "SCREEN HEIGHT", size=0.25)
    survey.text((11.6, 4.93), "SEPARATE GAUGE", size=0.21)
    return survey


def fixtures(s: dict[str, int]) -> OpticalSurvey:
    survey = OpticalSurvey(
        "INSTALLED EMITTERS AND SCREEN / FLOOR X-Y",
        (-2, 23, -6, 6),
        y_ticks=2,
        theme="clay",
    )
    survey.rail(
        (s["first_x"], s["first_y"]),
        (s["second_x"], s["second_y"]),
        WOOD,
        width=0.23,
    )
    for key, label in (("first", "TRIAL"), ("second", "SECOND")):
        survey.witness(
            key,
            (s[key + "_x"], s[key + "_y"]),
            x=key + "_x",
            y=key + "_y",
            color=LIGHT,
            label=label,
        )
    pos = s["screen"]
    survey.rail(
        (pos, s["screen_lo"]), (pos, s["screen_hi"]), STEEL, width=0.35, flush=True
    )
    survey.witness("low_edge", (pos, s["screen_lo"]), x="screen", y="screen_lo")
    survey.witness(
        "high_edge", (pos, s["screen_hi"]), y="screen_hi", label="SCREEN END"
    )
    return survey


def mats(s: dict[str, int]) -> OpticalSurvey:
    survey = OpticalSurvey("MATS / FLOOR X-Y", (20, 27, -4, 4), y_ticks=2)
    for c, color in zip("ABCD", COLORS, strict=True):
        xa, xb = s[c + "x0"], s[c + "x1"]
        a, b = s[c + "0"], s[c + "1"]
        survey.rect(((xa + xb) / 2, (a + b) / 4), (xb - xa, (b - a) / 2), color)
        survey.witness(c + "0", (xa, a), x=c + "x0", y=c + "0", color=IVORY)
        survey.witness(c + "1", (xb, b), x=c + "x1", y=c + "1", color=IVORY, label=c)
    return survey


def idle_screen() -> OpticalSurvey:
    survey = OpticalSurvey(
        "FOLDED YARD SCREEN / SERVICE TROLLEY", (0, 11, 0, 7), theme="linen"
    )
    survey.rect((5.3, 3.5), (7.2, 4.5), WOOD, height=0.15)
    survey.rail((3, 2), (6, 5), STEEL, width=0.41)
    survey.rail((6, 5), (8, 3), STEEL, width=0.41)
    survey.witness("clasp", (6, 5), color=RUST, label="FOLD CLASP")
    survey.text((5.6, 0.8), "UNINSTALLED SPARE", size=0.26)
    return survey


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        survey.plate for survey in (section(s), fixtures(s), mats(s), idle_screen())
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
