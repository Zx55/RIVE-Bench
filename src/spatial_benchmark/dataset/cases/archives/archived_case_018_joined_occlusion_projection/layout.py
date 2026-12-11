"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    STEEL,
    TEAL,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "joined_occlusion_projection"
TITLE = "Joined Occlusion Projection"
QUERY = CASE_ID
QUESTION = "From which stations do the two opaque screens hide the entire marked strip? Both screens extend above the eye, which is level with the strip. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}

State = dict[str, int]
BASE = {
    "near0": -3,
    "near1": 1,
    "far0": -7,
    "far1": -3,
    "tag0": -6,
    "tag1": 0,
    "eyeA": -5,
    "eyeB": -2,
    "eyeC": 6,
    "eyeD": 8,
}
TWIN = BASE | {"far1": 0}
CONTROLS = {
    "without_1": (BASE | {"eyeA": -1}, "AB"),
    "without_2": (BASE | {"near0": -5}, "AB"),
    "without_3": (BASE | {"far1": 0}, "AB"),
    "without_4": (BASE | {"tag1": -4}, "AB"),
    "paired": (BASE | {"far1": 0}, "AB"),
}


def shadow(source: int, at: int, low: int, high: int) -> tuple[F, F]:
    return tuple(F(source) + F(12, at) * (q - source) for q in (low, high))


def interval_covers(low: F, high: F, first: tuple[F, F], second: tuple[F, F]) -> bool:
    a, b = sorted((first, second))
    return (
        (a[0] < low and high < a[1])
        or (b[0] < low and high < b[1])
        or (a[0] < low and high < b[1] and b[0] < a[1])
    )


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    eye = s["eye" + c]
    a = shadow(eye, 4, s["near0"], s["near1"])
    b = shadow(eye, 8, s["far0"], s["far1"])
    lo, hi = s["tag0"], s["tag1"]
    if omit == "no_depth_difference":
        b = shadow(eye, 4, s["far0"], s["far1"])
    hit = interval_covers(F(lo), F(hi), a, b)
    if omit == "only_one_screen_can_count":
        hit = any(u < lo and hi < v for u, v in (a, b))
    if omit == "assume_no_gap":
        hit = min(a[0], b[0]) < lo and hi < max(a[1], b[1])
    return {"shadows": (a, b), "target": (lo, hi), "pass": hit}


def answer(s: State) -> str:
    return "".join(c for c in "ABCD" if trace(s, c)["pass"])


def stations(
    title: str,
    s: dict[str, int],
    prefix: str,
    bounds: tuple[int, int],
    *,
    square: bool = False,
) -> Plate:
    low, high = bounds
    p = OpticalSurvey(title, (-1, 12, low, high), theme="limestone")
    for i, c in enumerate("ABCD"):
        x = 1 + 3 * i
        y = s[prefix + c]
        p.rail((x, low + 0.29), (x, high - 0.29), STEEL, width=0.105)
        if square:
            p.rect((x, y), (0.64, 0.64), STONE, height=0.22)
        else:
            p.accent((x, y), STONE, radius=0.24)
        p.witness(prefix + c, (x, y), y=prefix + c, label=c)
    return p.plate


def spare() -> Plate:
    p = OpticalSurvey("TRANSPORT STAND", (0, 10, 0, 6), theme="linen")
    p.rect((5, 3.5), (6.2, 1.1), STEEL, height=0.38)
    p.rail((2.3, 1.8), (3.3, 3.4), TEAL, width=0.26)
    p.rail((6.7, 3.4), (7.7, 1.8), TEAL, width=0.26)
    p.text((5, 0.65), "Divider off the floor catches")
    return p.plate


def plates(s: State) -> list[Plate]:
    eyes = stations("STATION EYES AT X=0 / FLOOR PLAN", s, "eye", (-8, 10))
    plates = [eyes]
    for x, prefix, name, bounds in [
        (4, "near", "NEAR OPAQUE SCREEN", (-6, 5)),
        (8, "far", "FAR OPAQUE SCREEN", (-10, 3)),
        (12, "tag", "MARKED STRIP", (-9, 3)),
    ]:
        lo, hi = s[prefix + "0"], s[prefix + "1"]
        p = OpticalSurvey(
            f"{name} / X={x}",
            (x - 4, x + 4, *bounds),
            theme="clay" if prefix == "tag" else "slate",
        )
        p.rail((x, lo), (x, hi), STONE if prefix == "tag" else STEEL, width=0.46)
        p.witness(prefix + "0", (x, lo), y=prefix + "0")
        p.witness(prefix + "1", (x, hi), y=prefix + "1")
        p.text((x + 2, bounds[0] + 0.55), "FLOOR PLAN")
        plates.append(p.plate)
    return [*plates, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
