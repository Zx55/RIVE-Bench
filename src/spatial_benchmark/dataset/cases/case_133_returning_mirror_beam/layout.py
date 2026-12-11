"""Authored geometry for returning mirror beam."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    SILVER,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    horizontal_candidates,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "returning_mirror_beam"
TITLE = "Returning mirror beam"
QUERY = "optics_returning_mirror_beam"
QUESTION = "Which receiver strips are lit along their whole length by rays that bounce once off the installed mirror? Test one strip at a time. The emitter is a point and the flat screen is opaque on both sides. Select all that apply."
OPTIONS = {c: "Strip" + " " + c for c in "ABCD"}
BASE = {
    "lamp": 0,
    "mirror": 8,
    "recv": 2,
    "baffle": 4,
    "m0": 0,
    "m1": 11,
    "k0": 4,
    "k1": 6,
    "A0": 2,
    "A1": 4,
    "B0": 8,
    "B1": 10,
    "C0": 11,
    "C1": 12,
    "D0": 16,
    "D1": 17,
}
TWIN = BASE | {"k0": 2, "k1": 4}
CONTROLS = {"answer_changing_fixture": (TWIN, "D")}


def answer(s: dict[str, int]) -> str:
    v = 2 * s["mirror"] - s["lamp"]
    den = v - s["recv"]
    h = F(v - s["mirror"], den)
    back = F(v - s["baffle"], den)
    out = h * F(s["baffle"] - s["lamp"], s["mirror"] - s["lamp"])
    return "".join(
        c
        for c in "ABCD"
        if s["m0"] <= h * s[c + "0"]
        and h * s[c + "1"] <= s["m1"]
        and all(
            k * s[c + "1"] < s["k0"] or s["k1"] < k * s[c + "0"] for k in (out, back)
        )
    )


def plates(s: dict[str, int]) -> list[Plate]:
    source = OpticalSurvey(
        "POINT EMITTER AND RECEIVER DATUM", (-2, 7, -2, 6), theme="slate"
    )
    source.rect((-0.48, 0), (0.63, 1.0), STEEL, height=0.22)
    source.witness("lamp", (s["lamp"], 0), x="lamp", color=LIGHT, label="POINT EMITTER")
    for k in range(-1, 6):
        source.rail((s["recv"], k), (s["recv"], k + 0.25), IVORY, width=0.053)
    source.witness("recv", (s["recv"], 4), x="recv", color=TEAL, label="RECEIVER DATUM")
    mirror = OpticalSurvey(
        "FINITE SILVER FACE / SHARED DATUM", (0, 10, -2, 7), y_ticks=2, theme="clay"
    )
    x = s["mirror"]
    mirror.rect((x + 0.28, 2.75), (0.38, 5.5), WOOD, height=0.19)
    mirror.interval(
        "m", s["m0"], s["m1"], x, axis="y", color=SILVER, label="SILVER FACE"
    )
    mirror.witness("mirror", (x, 6), x="mirror", color=BRASS)
    mirror.arrow((x - 0.22, 3), (x - 1.8, 3), TEAL)
    b = OpticalSurvey(
        "TWO-SIDED WORKING SCREEN", (0, 9, -1, 5), y_ticks=2, theme="slate"
    )
    u = s["baffle"]
    b.interval(
        "k", s["k0"], s["k1"], u, axis="y", color=STEEL, label="OPAQUE BOTH FACES"
    )
    b.read("baffle", "k0", "x", u)
    b.text((2, -0.5), "LAMP / RETURN SIDE", size=0.26)
    b.text((7, -0.5), "MIRROR SIDE", size=0.26)
    receiver = horizontal_candidates(
        s, title="RECEIVER / TRANSVERSE REGISTER", bounds=(0, 10, 0, 8), ticks=2
    )
    return [
        source.plate,
        mirror.plate,
        b.plate,
        receiver,
        spare_plate("SPARE SINGLE-FACE DEFLECTOR", "RAISED SHOE / UNUSED"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
