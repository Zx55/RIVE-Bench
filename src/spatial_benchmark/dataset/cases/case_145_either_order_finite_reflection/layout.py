"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    SILVER,
    STEEL,
    TEAL,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "either_order_finite_reflection"
TITLE = "Either Order Finite Reflection"
QUERY = CASE_ID
QUESTION = "From which stations can the label be seen after exactly one reflection in each installed mirror, in either order? Keep the eye at the label's height. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}

State = dict[str, int]
BASE = {
    "tx": 2,
    "ty": 3,
    "v0": 3,
    "v1": 7,
    "h0": 2,
    "h1": 7,
    "xA": 5,
    "yA": -6,
    "xB": -6,
    "yB": 4,
    "xC": 0,
    "yC": -7,
    "xD": -5,
    "yD": 6,
}
TWIN = BASE | {"h0": 4}
CONTROLS = {
    "without_1": (BASE | {"tx": 0}, "B"),
    "without_2": (BASE | {"xB": -8}, "C"),
    "without_3": (BASE | {"v0": 5}, "B"),
    "without_4": (BASE | {"h0": 4}, "C"),
    "paired": (BASE | {"h0": 4}, "C"),
}


def value(s: State, c: str, *keys: str) -> tuple[int, ...]:
    return tuple(s[k + c] for k in keys)


def open_between(x: F, lo: int, hi: int) -> bool:
    return lo < x < hi


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    ox, oy = value(s, c, "x", "y")
    tx, ty = s["tx"], s["ty"]
    dx, dy = 16 - tx - ox, 16 - ty - oy
    time_x, time_y = F(8 - ox, dx), F(8 - oy, dy)
    y_at_x, x_at_y = oy + dy * time_x, ox + dx * time_y
    if time_x < time_y:
        x_at_y = 16 - x_at_y
    else:
        y_at_x = 16 - y_at_x
    left = open_between(y_at_x, s["v0"], s["v1"])
    upper = open_between(x_at_y, s["h0"], s["h1"])
    return {
        "order": "vertical then horizontal"
        if time_x < time_y
        else "horizontal then vertical",
        "hits": (y_at_x, x_at_y),
        "order_gap": abs(time_x - time_y),
        "pass": time_x != time_y
        and (left or omit == "ignore_vertical_span")
        and (upper or omit == "ignore_horizontal_span")
        and (time_x < time_y or omit != "vertical_first_only"),
    }


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def spare() -> Plate:
    p = OpticalSurvey("CLIPPED MIRROR SAMPLE", (0, 10, 0, 6), theme="linen")
    p.rail((2.4, 2.2), (7.1, 4.3), SILVER, width=0.48)
    p.rect((3, 2.45), (0.74, 0.59), STEEL, height=0.32)
    p.rect((6.4, 4), (0.74, 0.59), STEEL, height=0.32)
    p.text((5, 0.65), "Storage edge clamps")
    return p.plate


def plates(s: State) -> list[Plate]:
    tag = OpticalSurvey("TARGET LABEL / SHARED XY PLAN", (-8, 10, -8, 10), theme="clay")
    tag.rect((s["tx"], s["ty"]), (1.15, 0.62), STEEL, height=0.31)
    tag.witness("tag", (s["tx"], s["ty"]), x="tx", y="ty", label="Label")
    tag.arrow((0, 7.7), (2.6, 7.7), TEAL)
    tag.text((4.3, 7.7), "X")

    eyes = OpticalSurvey("EYE STATIONS / SHARED XY PLAN", (-9, 10, -9, 9))
    for c in "ABCD":
        x, y = s["x" + c], s["y" + c]
        eyes.accent((x, y), STONE, radius=0.31)
        eyes.witness(c, (x, y), x="x" + c, y="y" + c, label=c)
    v = OpticalSurvey(
        "MIRROR AT X=8 / SILVERED TOWARD LOWER X", (0, 11, -1, 10), theme="slate"
    )
    v.rail((8, s["v0"]), (8, s["v1"]), SILVER, width=0.32)
    v.witness("v0", (8, s["v0"]), y="v0")
    v.witness("v1", (8, s["v1"]), y="v1")
    v.arrow((8.2, 0.8), (5.5, 0.8), TEAL)
    h = OpticalSurvey(
        "MIRROR AT Y=8 / SILVERED TOWARD LOWER Y", (-1, 10, 0, 11), theme="slate"
    )
    h.rail((s["h0"], 8), (s["h1"], 8), SILVER, width=0.32)
    h.witness("h0", (s["h0"], 8), x="h0")
    h.witness("h1", (s["h1"], 8), x="h1")
    h.arrow((1, 8.1), (1, 5.5), TEAL)
    return [tag.plate, eyes.plate, v.plate, h.plate, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
