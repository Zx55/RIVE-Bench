"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    RUST,
    STEEL,
    TEAL,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)

CASE_ID = "pinhole_receiver_inversion"
TITLE = "Pinhole Receiver Inversion"
QUERY = CASE_ID
QUESTION = (
    "Which marked pad catches the spot from the lamp through the pinhole? Choose one."
)
OPTIONS = {"A": "Pad A", "B": "Pad B", "C": "Pad C", "D": "Pad D"}

State = dict[str, int]
BASE = {
    "stand": 4,
    "throw": 8,
    "lamp": 2,
    "hole": 1,
    "padA": -4,
    "padB": -1,
    "padC": 3,
    "padD": 5,
}
TWIN = BASE | {"hole": 3}
CONTROLS = {
    "without_1": (BASE | {"hole": 3}, "D"),
    "without_2": (BASE | {"throw": 20}, "A"),
    "without_3": (BASE | {"padA": -1, "padB": -4}, "A"),
    "paired": (BASE | {"hole": 3}, "D"),
}


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    offset = F(s["hole"]) + F(s["throw"], s["stand"]) * (s["hole"] - s["lamp"])
    if omit == "unreflected":
        offset = F(s["hole"]) + F(s["throw"], s["stand"]) * (s["lamp"] - s["hole"])
    return {
        "land": offset,
        "gap": abs(offset - s["pad" + c]),
        "pass": abs(offset - s["pad" + c]) < 1,
    }


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def spare() -> Plate:
    p = OpticalSurvey("DRILL ALIGNMENT CARD", (0, 10, 0, 6), theme="linen")
    p.rect((5, 2.6), (4.1, 1.25), STEEL, height=0.24)
    p.rect((5.6, 3.18), (0.33, 1.72), RUST, height=0.24)
    p.text((5, 0.65), "Unbored brass thread")
    return p.plate


def plates(s: State) -> list[Plate]:
    line = OpticalSurvey("LAMP AND PINHOLE / PLAN", (-6, 3, -3, 5), theme="slate")
    line.rail((0, -2.8), (0, s["hole"] - 0.25), STEEL, width=0.21)
    line.rail((0, s["hole"] + 0.25), (0, 4.8), STEEL, width=0.21)
    line.accent((-4, s["lamp"]), CREAM, radius=0.27)
    line.witness("lamp", (-4, s["lamp"]), y="lamp", label="Lamp center")
    line.witness("hole", (0, s["hole"]), y="hole", label="Pinhole center")
    line.arrow((-3.5, -2.3), (-1.2, -2.3), TEAL)

    axial = OpticalSurvey("EMITTER, PINHOLE, RECEIVER / SIDE", (-6, 11, -2, 3))
    axial.rail((-s["stand"], 1), (s["throw"], 1), STEEL, width=0.11)
    for x, label in ((-s["stand"], "Lamp"), (0, "Pinhole"), (s["throw"], "Receiver")):
        axial.rail((x, -0.3), (x, 2), STEEL, width=0.12)
        axial.text((x, 2.4), label)
    axial.witness("throw", (s["throw"], 1), x="throw")
    axial.witness("neg_stand", (-s["stand"], 1))
    axial.rail((0, -1.1), (s["stand"], -1.1), TEAL, width=0.13)
    axial.witness("stand", (s["stand"], -1.1), x="stand", label="Source spacing")

    pads = OpticalSurvey(
        "RECEIVER SURFACE / SAME LATERAL DATUM", (-3, 5, -6, 7), theme="clay"
    )
    pads.rail((1, -5.2), (1, 6.2), STEEL, width=0.38)
    for c in "ABCD":
        y = s["pad" + c]
        pads.rect((1, y), (1.05, 1.65), STONE, height=0.22)
        pads.witness("pad" + c, (1, y), y="pad" + c, label=c, color=CREAM)
    return [line.plate, axial.plate, pads.plate, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
