"""Measured geometry and physical observations for High-shelf parallax."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from fractions import Fraction
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    TEAL,
    WOOD,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT

CASE_ID = "high_shelf_parallax"
PERMUTATION = "CBAD"
OPTIONS = {
    "A": "Mats 3 and 4",
    "B": "Mats 1 and 3",
    "C": "Mats 2 and 3",
    "D": "Mats 1 and 2",
}

State = dict[str, int]
BASE = dict(
    m1=-32,
    m2=-20,
    m3=-4,
    m4=4,
    nearX=0,
    nearY=16,
    farX=12,
    farY=32,
    screenY=8,
    lo=-19,
    hi=8,
    offset=0,
)
TWIN = BASE | {"offset": 16}
CONTROL_WORLDS = {
    "omit_view_1": BASE | {"m1": -24},
    "omit_view_2": BASE | {"lo": -23},
    "omit_view_3": TWIN,
}
PAIRS = ((2, 3), (1, 3), (3, 4), (1, 2))


def solve(s: State) -> str:
    def reading(i: int) -> tuple[bool, Fraction]:
        x = s[f"m{i}"] + s["offset"]
        p = x + Fraction(s["screenY"] * (s["nearX"] - x), s["nearY"])
        q = x + Fraction(s["screenY"] * (s["farX"] - x), s["farY"])
        return s["lo"] < p < s["hi"] and s["lo"] < q < s["hi"], p - q

    def visible_reversal(pair: tuple[int, int]) -> bool:
        (u, a), (v, b) = map(reading, pair)
        return u and v and a * b < 0

    return "".join(c for c, p in zip("ABCD", PAIRS, strict=True) if visible_reversal(p))


def carrier(s: State) -> Plate:
    view = Survey("Mats on the movable carrier", (-9.5, 4, -2.6, 2.5), theme="clay")
    view.axis("x", -36, 12, values_per_tick=4)
    view.rect((-3.15, 0), (12.75, 1.47), WOOD, height=0.3)
    for i, tint in enumerate(PAINT[:4], 1):
        tag = f"m{i}"
        x = s[tag] / 4
        view.rect((x, 0), (0.72, 0.78), tint, height=0.11, foot=0.54)
        view.mark(tag, (x, 0), label=str(i), z=0.67, label_offset=(0.0, 0.45))
        view.read(tag, tag, "x", s[tag], ticks=4)
    return view.plate


def survey(s: State) -> Plate:
    view = Survey(
        "Crate centers and screening panel", (-6.3, 5.4, -0.9, 9.2), theme="limestone"
    )
    view.axis("x", -24, 20, values_per_tick=4)
    view.axis("y", 0, 36, values_per_tick=4)
    y = s["screenY"] / 4
    for tag, outer in (("lo", -6.0), ("hi", 5.0)):
        edge = s[tag] / 4
        view.rect(
            ((edge + outer) / 2, y), (abs(edge - outer), 0.28), STEEL, height=0.49
        )
        view.mark(tag, (edge, y), color=BRASS, z=0.76)
        view.read(tag, tag, "x", s[tag], ticks=4)
    view.mark("screenY", (4.7, y), label="PANEL", z=0.78)
    view.read("screenY", "screenY", "y", s["screenY"], ticks=4)
    for item, col in (("near", RUST), ("far", TEAL)):
        x, y = s[item + "X"] / 4, s[item + "Y"] / 4
        view.rect((x, y), (0.79, 0.89), col, height=0.41)
        view.mark(item, (x, y), label=item.upper(), z=0.69)
        view.read(item + "X", item, "x", s[item + "X"], ticks=4)
        view.read(item + "Y", item, "y", s[item + "Y"], ticks=4)
    return view.plate


def fitted(s: State) -> Plate:
    view = Survey(
        "Attached receiver at the survey datum", (-3.0, 7.0, -2.3, 2.3), theme="slate"
    )
    view.axis("x", -8, 24, values_per_tick=4)
    view.rect((2.2, -0.35), (8.4, 1.1), STEEL, height=0.22)
    view.rect((s["offset"] / 4, 0.28), (0.66, 0.91), TEAL, height=0.34)
    view.mark(
        "offset",
        (s["offset"] / 4, 0.28),
        z=0.68,
        label="SEATED SQUARE KEY",
        label_offset=(1.04, 0.53),
    )
    view.read("offset", "offset", "x", s["offset"], ticks=4)
    view.text((2, -1.36), "SHELF DATUM / RECEIVE THE MAT CARRIER", size=0.23)
    return view.plate


def plates(s: State) -> list[Plate]:
    return [
        carrier(s),
        survey(s),
        fitted(s),
        foil(
            "Spare mat receiver",
            identity="ROUND PIN / CARRIER NOT ENGAGED",
            shape="circle",
            span=7.3,
            offsets=(-2.4, 1.1),
            theme=0,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
