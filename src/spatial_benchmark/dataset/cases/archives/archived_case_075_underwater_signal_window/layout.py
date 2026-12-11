"""Authored geometry for underwater signal window."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    GLASS,
    IVORY,
    LIGHT,
    SILVER,
    STEEL,
    WATER,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "underwater_signal_window"
TITLE = "Underwater signal window"
QUERY = "optics_underwater_signal_window"
QUESTION = "Which emitter can send its beam through the marked window in the tank floor? Test one emitter at a time. Use indices 1 for air and 4/3 for water. Select all that apply."
OPTIONS = {c: "Emitter" + " " + c for c in "ABCD"}
BASE = {
    "run": 3,
    "rise": 4,
    "height": 4,
    "depth": -8,
    "slot0": 6,
    "slot1": 9,
    "A": 0,
    "B": -4,
    "C": 3,
    "D": -9,
}
TWIN = BASE | {"depth": -16}
CONTROLS = {"answer_changing_fixture": (TWIN, "B")}


def answer(s: dict[str, int]) -> str:
    from math import sqrt

    air = F(s["height"] * s["run"], s["rise"])
    water = -9 * s["depth"] / sqrt(319)
    return "".join(c for c in "ABCD" if s["slot0"] < s[c] + air + water < s["slot1"])


def plates(s: dict[str, int]) -> list[Plate]:
    beam = OpticalSurvey("MOUNTED AIR DIRECTION JIG", (-2, 8, -2, 7), theme="slate")
    beam.rail((0, s["rise"]), (s["run"], 0), LIGHT, width=0.22)
    beam.rect((-0.4, 4.2), (1, 0.75), STEEL, height=0.24)
    beam.witness("rise", (0, s["rise"]), y="rise", color=LIGHT, label="JIG START")
    beam.witness("run", (s["run"], 0), x="run", color=BRASS, label="JIG FOOT")
    beam.text((-0.1, -0.8), "JIG X ZERO / SURFACE HEIGHT", size=0.26)

    tank = OpticalSurvey(
        "OPERATING TANK / EXPOSED WATERLINE", (-12, 12, -18, 7), theme="clay"
    )
    h = s["height"]
    d = -s["depth"]
    tank.rect((0, -d / 2), (21, d), WATER, height=0.09)
    tank.rail((-11, 0), (11, 0), SILVER, width=0.22)
    tank.rail((-11, -d), (11, -d), STEEL, width=0.34)
    tank.rail((-10, h), (10, h), WOOD, width=0.24)
    tank.text((0, 0.55), "FREE WATER SURFACE")
    tank.witness(
        "launch_height",
        (10, h),
        y="height",
        color=BRASS,
        label="EMITTER LEVEL",
        offset=(-1.85, 0.24),
    )
    tank.witness("floor", (-10, -d), color=IVORY, label="TANK FLOOR")
    tank.read("depth", "floor", "y", -d)

    emitters = OpticalSurvey(
        "LAUNCH SLOTS AND BOTTOM SENSOR REGISTER", (-11, 13, -1, 8), theme="slate"
    )
    emitters.rail((-10, 2), (10, 2), WOOD, width=0.25)
    for c, color in zip("ABCD", COLORS, strict=True):
        emitters.witness(c, (s[c], 2), x=c, color=color, label=c)
    emitters.interval(
        "slot", s["slot0"], s["slot1"], 6, axis="x", color=GLASS, label="FLOOR WINDOW"
    )
    return [
        beam.plate,
        tank.plate,
        emitters.plate,
        spare_plate("SPARE TEST OPTICS", "CURVED LENS / DISCONNECTED", fixture="lens"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
