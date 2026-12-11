"""Authored geometry for view width across a blocked window."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "blocked_window_banners"
TITLE = "View width across a blocked window"
QUERY = "optics_blocked_window_banners"
QUESTION = "With one banner hung at a time, which banners appear wider in total than the gauge from the fixed eyepiece? Add the widths of any separate visible fragments. The gauge is an eyepiece reference. Select all that apply."
OPTIONS = {c: "Banner" + " " + c for c in "ABCD"}
BASE = {
    "wx": 10,
    "gauge_x": 20,
    "gauge": 4,
    "open0": -6,
    "open1": 6,
    "block0": 0,
    "block1": 3,
    "A0x": 20,
    "A0y": -5,
    "A1x": 40,
    "A1y": 2,
    "B0x": 35,
    "B0y": 2,
    "B1x": 20,
    "B1y": 6,
    "C0x": 20,
    "C0y": -3,
    "C1x": 40,
    "C1y": 12,
    "D0x": 40,
    "D0y": -4,
    "D1x": 20,
    "D1y": 2,
}
TWIN = BASE | {"block0": -3, "block1": 0}
CONTROLS = {"answer_changing_fixture": (TWIN, "BC")}


def answer(s: dict[str, int]) -> str:
    unit = F(s["gauge_x"], 2 * s["wx"])
    lo, hi = (s["open" + k] * unit for k in "01")
    left, right = (s["block" + k] * unit for k in "01")
    answer = ""
    for c in "ABCD":
        a, b = sorted(F(s["gauge_x"] * s[c + k + "y"], s[c + k + "x"]) for k in "01")
        visible = max(F(0), min(b, left) - max(a, lo)) + max(
            F(0), min(b, hi) - max(a, right)
        )
        if visible > s["gauge"]:
            answer += c
    return answer


def plates(s: dict[str, int]) -> list[Plate]:
    eye = OpticalSurvey("FIXED EYEPIECE / GAUGE SCALE", (0, 23, -3, 7), theme="slate")
    eye.rail((0, 0), (22, 0), STEEL, width=0.16)
    eye.rect((1.2, 0.8), (2, 1.5), WOOD, height=0.19)
    eye.witness("eye", (0, 0), color=LIGHT, label="EYE CENTRE")
    eye.witness(
        "gauge_x",
        (s["gauge_x"], 0),
        x="gauge_x",
        label="GAUGE PROJECTION PLANE",
        color=BRASS,
        offset=(-2.1, 0.2),
    )
    eye.rail((s["gauge_x"], 0), (s["gauge_x"], s["gauge"]), TEAL, width=0.34)
    eye.text((s["gauge_x"] - 2.5, 4), "GAUGE / NOT IN RAY PATH", size=0.25)
    eye.witness("gauge", (s["gauge_x"], s["gauge"]), y="gauge", color=TEAL)
    eye.text((s["gauge_x"] - 1, 1), "OFFSET DISPLAY", size=0.24)

    window = OpticalSurvey(
        "FINITE OPENING WITH OPAQUE INSERT", (5, 16, -9, 9), y_ticks=2, theme="clay"
    )
    x = s["wx"]
    window.rail((x, -16), (x, s["open0"]), STEEL, width=0.38)
    window.rail((x, s["open1"]), (x, 16), STEEL, width=0.38)
    for k in "01":
        window.witness("open" + k, (x, s["open" + k]), y="open" + k, color=IVORY)
    window.read("wx", "open0", "x", x)
    window.interval(
        "block",
        s["block0"],
        s["block1"],
        x,
        axis="y",
        color=RUST,
        label="OPAQUE INSERT",
    )
    window.text((x - 1.7, 3.2), "INNER EDGE", size=0.25)

    views = []
    for names in ("AB", "CD"):
        banners = OpticalSurvey(
            f"BANNERS {names} / INDIVIDUAL MOUNTS", (17, 45, -9, 15), theme="slate"
        )
        for c in names:
            color = COLORS["ABCD".index(c)]
            points = [(s[c + k + "x"], s[c + k + "y"]) for k in "01"]
            banners.rail(*points, color, width=0.25)
            for i, (k, (xx, yy)) in enumerate(zip("01", points, strict=True)):
                name = c + k
                banners.witness(
                    name,
                    (xx, yy),
                    x=name + "x",
                    y=name + "y",
                    color=color,
                    label=c if i == 1 else None,
                )
        views.append(banners.plate)
    return [
        eye.plate,
        window.plate,
        *views,
        spare_plate("SPARE SIGN FRAME", "EDGE-ON PARKING RACK"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
