"""Authored geometry for opposed shutter timing."""

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    LIGHT,
    RUST,
    SILVER,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "opposed_shutter_timing"
TITLE = "Opposed shutter timing"
QUERY = "optics_opposed_shutter_timing"
QUESTION = "Which stations can send light to their receivers at some time before the stop? The two shutters start together. Test each station separately, using the thin beam shown. Select all that apply."
OPTIONS = {c: "Station" + " " + c for c in "ABCD"}
BASE = {
    "travel": 10,
    "half": 2,
    "NA": -3,
    "NB": -2,
    "NC": -9,
    "ND": -6,
    "FA": 4,
    "FB": 8,
    "FC": 8,
    "FD": 8,
}
TWIN = BASE | {"travel": 5}
CONTROLS = {"answer_changing_fixture": (TWIN, "A")}


def answer(s: dict[str, int]) -> str:
    h = s["half"]
    return "".join(
        c
        for c in "ABCD"
        if max(0, -h - s["N" + c], s["F" + c] - h)
        < min(s["travel"], h - s["N" + c], s["F" + c] + h)
    )


def plates(s: dict[str, int]) -> list[Plate]:
    drive = OpticalSurvey("LINKED RACKS / SHARED START", (-2, 13, -3, 6), theme="slate")
    drive.rect((4, 1), (2, 3), WOOD, height=0.16)
    drive.accent((4, 1), BRASS, radius=0.43)
    drive.text((4, 2.9), "COMMON DRIVE", size=0.25)
    drive.rail((2, -2), (2, 5), STEEL, width=0.22)
    drive.rail((6, -2), (6, 5), STEEL, width=0.22)
    drive.arrow((1, 0.3), (1, 3.8), TEAL)
    drive.arrow((7, 3.8), (7, 0.3), RUST)
    drive.text((0.8, -1), "NEAR / UP", size=0.26)
    drive.text((7.3, -1), "FAR / DOWN", size=0.26)
    drive.text((4, -2.4), "EQUAL RACK PITCH", size=0.28)
    drive.rail((11, 0), (11, s["half"]), SILVER, width=0.23)
    drive.witness(
        "half",
        (11, s["half"]),
        y="half",
        color=BRASS,
        label="HALF OPENING",
        offset=(-0.9, 0.26),
    )

    windows = []
    for face in ("N", "F"):
        z = OpticalSurvey(
            ("NEAR" if face == "N" else "FAR") + " APERTURES / START",
            (0, 13, -13, 12),
            theme="clay",
        )
        z.rail((0.7, 0), (12.3, 0), LIGHT, width=0.085)
        for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
            x = 2 + 3 * i
            y = s[face + c]
            z.rail((x, -12), (x, y - s["half"]), STEEL, width=0.36, flush=True)
            z.rail((x, y + s["half"]), (x, 11), STEEL, width=0.36, flush=True)
            z.witness(face + c, (x, y), y=face + c, color=color)
            z.text((x, -12.75), c, size=0.31)
        z.text((6.5, 0.58), "BEAM HEIGHT", size=0.26)
        windows.append(z.plate)
    stop = OpticalSurvey("COMMON MOTOR TRAVEL STOP", (-2, 13, -1, 6), theme="slate")
    stop.rail((0, 2), (11, 2), STEEL, width=0.32)
    stop.witness("zero", (0, 2), color=BRASS, label="START")
    stop.witness("max", (s["travel"], 2), x="travel", color=RUST, label="STOP")
    stop.arrow((0, 1.35), (1.9, 1.35), TEAL)
    return [
        drive.plate,
        *windows,
        stop.plate,
        spare_plate("UNMESHED TEST RACK", "NO INSTALLED SHUTTER", fixture="rack"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
