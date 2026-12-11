"""Authored geometry for parallel glass offset."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    GLASS,
    LIGHT,
    SILVER,
    STEEL,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "parallel_glass_offset"
TITLE = "Parallel glass offset"
QUERY = "optics_parallel_glass_offset"
QUESTION = "Which detector strip is struck by the beam after it leaves the installed plate? Use ray optics, air index 1 and plate index 1.56. The plate faces are parallel. Select all that apply."
OPTIONS = {c: "Strip" + " " + c for c in "ABCD"}
BASE = {
    "dx": 4,
    "dy": 3,
    "enter": 8,
    "exit": 20,
    "recv": 36,
    "A0": 17,
    "A1": 21,
    "B0": 22,
    "B1": 25,
    "C0": 26,
    "C1": 28,
    "D0": 29,
    "D1": 32,
}
TWIN = BASE | {"exit": 32}
CONTROLS = {"answer_changing_fixture": (TWIN, "A")}


def answer(s: dict[str, int]) -> str:
    t = s["exit"] - s["enter"]
    y = F(s["dy"], s["dx"]) * (s["recv"] - t) + F(5, 12) * t
    return "".join(c for c in "ABCD" if s[c + "0"] < y < s[c + "1"])


def plates(s: dict[str, int]) -> list[Plate]:
    aim = OpticalSurvey("UNLIT EMITTER / LAUNCH JIG", (-2, 7, -2, 6), theme="clay")
    aim.rect((-0.7, 0), (1.2, 0.7), STEEL, height=0.18)
    aim.witness("zero", (0, 0), color=BRASS, label="LAUNCH ZERO")
    aim.rail((0, 0), (s["dx"], s["dy"]), LIGHT, width=0.21)
    aim.witness(
        "launcher",
        (s["dx"], s["dy"]),
        x="dx",
        y="dy",
        label="DIRECTION KEY",
        color=LIGHT,
    )
    glass = OpticalSurvey("INSTALLED PARALLEL PLATE", (0, 40, -1, 22), theme="slate")
    lo, hi = s["enter"], s["exit"]
    glass.rect(((lo + hi) / 2, 10.0), (hi - lo, 20), GLASS, height=0.39)
    glass.rail((lo, 0), (lo, 20), SILVER, width=0.24)
    glass.rail((hi, 0), (hi, 20), SILVER, width=0.24)
    glass.witness("entry", (lo, 0), x="enter", label="ENTRY FACE")
    glass.witness("exit", (hi, 0), x="exit", label="EXIT FACE")
    glass.text(((lo + hi) / 2, 5.1), "INDEX 1.56", size=0.32, z=0.68)
    recv = OpticalSurvey(
        "DETECTOR PLANE / LAUNCH ZERO REGISTER", (32, 44, 15, 34), theme="clay"
    )
    x = s["recv"]
    recv.rail((x, 16), (x, 33), STEEL, width=0.17)
    recv.witness("recv", (x, 16), x="recv", label="DETECTOR PLANE")
    for c, color in zip("ABCD", COLORS, strict=True):
        recv.interval(c, s[c + "0"], s[c + "1"], x, axis="y", color=color, label=c)
    return [
        aim.plate,
        glass.plate,
        recv.plate,
        spare_plate("SPARE OPTICAL SUPPORT", "CURVED INSERT / UNUSED", fixture="lens"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
