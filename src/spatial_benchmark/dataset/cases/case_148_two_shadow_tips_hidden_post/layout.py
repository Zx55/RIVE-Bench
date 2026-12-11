"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    IVORY,
    SHADOW,
    STEEL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)

CASE_ID = "two_shadow_tips_hidden_post"
TITLE = "Two Shadow Tips Hidden Post"
QUERY = CASE_ID
QUESTION = "Which strips are entirely in the post's shadow when only the test lamp is on? The two earlier trials used the same upright post. Select all that apply."
OPTIONS = {"A": "Strip A", "B": "Strip B", "C": "Strip C", "D": "Strip D"}

State = dict[str, int]
BASE = {
    "tip1": 40,
    "tip2": 36,
    "testx": 8,
    "testh": 8,
    "loA": 22,
    "hiA": 24,
    "loB": 27,
    "hiB": 29,
    "loC": 31,
    "hiC": 33,
    "loD": 34,
    "hiD": 36,
}
TWIN = BASE | {"testx": 14}
CONTROLS = {
    "without_1": (BASE | {"tip1": 38}, "BC"),
    "without_2": (BASE | {"tip2": 38}, "BC"),
    "without_3": (BASE | {"testx": 14}, "A"),
    "without_4": (BASE | {"loA": 20}, "B"),
    "paired": (BASE | {"testx": 14}, "A"),
}


def value(s: State, c: str, *keys: str) -> tuple[int, ...]:
    return tuple(s[k + c] for k in keys)


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    """Infer the peg from two observed shadow tips, then predict a taller lamp."""
    # Known lamp tops are (0,8) and (12,6). Tip-conditioned
    # lines for the peg top are z=8*(u-x)/u and z=6*(v-x)/(v-12).
    u, v = s["tip1"], s["tip2"]
    m, n = F(8, u), F(6, v - 12)
    x = (6 * F(v, v - 12) - 8) / (n - m)
    z = 8 - m * x
    if omit == "assume_peg_height_2":
        z, x = 2, F(3 * u, 4)
    lamp_x, lamp_h = s["testx"], s["testh"]
    tip = lamp_x + F(lamp_h, 1) / (lamp_h - z) * (x - lamp_x)
    a, b = sorted((x, tip))
    lo, hi = value(s, c, "lo", "hi")
    return {"peg": (x, z), "shadow": (a, b), "pass": a < lo and hi < b}


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def spare() -> Plate:
    p = OpticalSurvey("PAPER FLAG / TEST RETAINER", (0, 10, 0, 6), theme="linen")
    p.rect((5, 3.5), (2.6, 2.5), WOOD, height=0.17)
    p.rail((2, 2.2), (3.85, 3.5), STEEL, width=0.27)
    p.rect((6.8, 3.5), (1.9, 0.65), SHADOW, height=0.055)
    p.text((5, 0.65), "Detached trial flag")
    return p.plate


def plates(s: State) -> list[Plate]:
    crops = []
    for stem, title, low, high in (
        ("tip1", "TRIAL 1 / LAMP X=0, HEIGHT 8", 33, 45),
        ("tip2", "TRIAL 2 / LAMP X=12, HEIGHT 6", 29, 43),
    ):
        p = OpticalSurvey(title, (low, high, -3, 4), theme="clay")
        x = s[stem]
        p.rect(((low + x) / 2, 0), (x - low, 1.65), SHADOW, height=0.058)
        p.witness(stem, (x, 0), x=stem, label="Distal shadow tip", color=IVORY)
        p.text(((low + high) / 2, -2.15), "FLOOR CROP / X RULER")
        crops.append(p.plate)
    lamp = OpticalSurvey("TEST LAMP / VERTICAL SECTION", (0, 17, -1, 11), theme="slate")
    x, h = s["testx"], s["testh"]
    lamp.rail((x, 0), (x, h), STEEL, width=0.26)
    lamp.accent((x, h), CREAM, radius=0.25)
    lamp.witness("testx", (x, h), x="testx", y="testh", label="Source")
    strips = OpticalSurvey("TARGET STRIPS / SAME LONGITUDINAL SECTION", (18, 39, -1, 9))
    for i, c in enumerate("ABCD"):
        y = 3.3
        strs = s["lo" + c], s["hi" + c]
        strips.rail((strs[0], y), (strs[1], y), STEEL, width=0.34)
        strips.witness(
            "lo" + c, (strs[0], y), x="lo" + c, label=c, offset=(-0.72, 0.29)
        )
        strips.witness("hi" + c, (strs[1], y), x="hi" + c)
    return [*crops, lamp.plate, strips.plate, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
