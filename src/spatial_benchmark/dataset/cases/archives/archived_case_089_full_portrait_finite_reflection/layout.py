"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    SILVER,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)

CASE_ID = "full_portrait_finite_reflection"
TITLE = "Full Portrait Finite Reflection"
QUERY = CASE_ID
QUESTION = "From the marked eye, which labels fit across the silver mirror over their full horizontal span? Use the plan at eye height. Select all that apply."
OPTIONS = {"A": "Label A", "B": "Label B", "C": "Label C", "D": "Label D"}

State = dict[str, int]
BASE = {
    "ey": 1,
    "eye": 6,
    "mlo": -2,
    "mhi": 4,
    "loA": -3,
    "hiA": 3,
    "dA": 3,
    "loB": 4,
    "hiB": 7,
    "dB": 9,
    "loC": -8,
    "hiC": -4,
    "dC": 6,
    "loD": 1,
    "hiD": 6,
    "dD": 2,
}
TWIN = BASE | {"mhi": 6}
CONTROLS = {
    "without_1": (BASE | {"mhi": 6}, "ABD"),
    "without_2": (BASE | {"loA": -5}, "B"),
    "without_3": (BASE | {"dA": 1}, "B"),
    "paired": (BASE | {"mhi": 6}, "ABD"),
}


def value(s: State, c: str, *keys: str) -> tuple[int, ...]:
    return tuple(s[k + c] for k in keys)


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    lo, hi, d = value(s, c, "lo", "hi", "d")
    width = s["mhi"] - s["mlo"]
    # A ray from the eye to the label's virtual image strikes the same mirror line.
    a, b = (F(d * s["ey"] + s["eye"] * p, d + s["eye"]) for p in (lo, hi))
    if omit == "ordinary_depth":
        a, b = (F(s["ey"] + p, 2) for p in (lo, hi))
    whole = s["mlo"] < a <= b < s["mhi"]
    clip = max(F(0), min(b, s["mhi"]) - max(a, s["mlo"]))
    return {
        "mirror_span": width,
        "image_ends": (a, b),
        "visible_span": clip,
        "pass": clip > 0 if omit == "any_part" else whole,
    }


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def spare() -> Plate:
    p = OpticalSurvey("SAMPLE FACE / WOOD BACK", (0, 10, 0, 6), theme="linen")
    p.rect((4.3, 2.8), (4.2, 2.3), WOOD, height=0.29)
    p.rail((2.5, 3.9), (6.5, 3.9), SILVER, width=0.26)
    p.rect((6.8, 2.8), (0.34, 1.7), STEEL, height=0.43)
    p.text((5, 0.65), "Uninstalled backed mirror")
    return p.plate


def plates(s: State) -> list[Plate]:
    m = OpticalSurvey("INSTALLED SILVER AND EYE / PLAN", (-2, 8, -5, 7), theme="slate")
    m.rail((0, s["mlo"]), (0, s["mhi"]), SILVER, width=0.27, flush=True)
    m.witness("mlo", (0, s["mlo"]), y="mlo")
    m.witness("mhi", (0, s["mhi"]), y="mhi")
    m.accent((s["eye"], s["ey"]), CREAM, radius=0.25)
    m.witness("eye", (s["eye"], s["ey"]), x="eye", y="ey", label="Marked eye")
    m.arrow((0.45, 0.1), (1.7, 0.1), TEAL)

    labels = OpticalSurvey(
        "FOUR LABELS / LATERAL SPANS", (-1, 12, -10, 9), theme="clay"
    )
    for i, c in enumerate("ABCD"):
        x = 2 + 3 * i
        low, high = s["lo" + c], s["hi" + c]
        labels.rail((x, low), (x, high), STEEL, width=0.35, flush=True)
        labels.witness("lo" + c, (x, low), y="lo" + c)
        labels.witness("hi" + c, (x, high), y="hi" + c)
        labels.text((x, -9.1), c)

    depth = OpticalSurvey("LABEL MOUNTS / DEPTH FROM SILVER", (-1, 12, -1, 9))
    depth.wall((0, 0), (0, 8), SILVER, height=0.37)
    for i, c in enumerate("ABCD"):
        y = 1 + 2 * i
        end = s["d" + c]
        depth.rail((0, y), (end, y), STEEL, width=0.12)
        depth.rect((end, y), (0.48, 0.75), STONE, height=0.25)
        depth.witness("d" + c, (end, y), x="d" + c, label=c)
    return [m.plate, labels.plate, depth.plate, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
