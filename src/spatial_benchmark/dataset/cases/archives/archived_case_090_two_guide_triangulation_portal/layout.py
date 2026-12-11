"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    IVORY,
    RUST,
    STEEL,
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

CASE_ID = "two_guide_triangulation_portal"
TITLE = "Two Guide Triangulation Portal"
QUERY = CASE_ID
QUESTION = "The same fixed tag is seen centered through both sighting guides. From which stations could you see it through the marked wall opening? Use the section at tag height. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}

State = dict[str, int]
BASE = {
    "guide1": -2,
    "cam1": -6,
    "guide2": 8,
    "cam2": 12,
    "sl0": 0,
    "sl1": 5,
    "eyeA": -10,
    "eyeB": -2,
    "eyeC": 2,
    "eyeD": 6,
}
TWIN = BASE | {"guide2": 10}
CONTROLS = {
    "without_1": (BASE | {"cam1": -8}, "ABCD"),
    "without_2": (BASE | {"guide2": 10}, "BC"),
    "without_3": (BASE | {"sl0": -2}, "ABCD"),
    "without_4": (BASE | {"eyeB": -6}, "CD"),
    "paired": (BASE | {"guide2": 10}, "BC"),
}


def open_between(x: F, lo: int, hi: int) -> bool:
    return lo < x < hi


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    p = F(s["guide1"] - s["cam1"], 4)
    q = F(s["guide2"] - s["cam2"], 4)
    x = F(s["cam2"] - s["cam1"], 1) / (p - q)
    y = s["cam1"] + p * x
    if omit == "assume_depth_12":
        x, y = F(12), s["cam1"] + 12 * p
    eye = s["eye" + c]
    hit = eye + F(6, 1) / x * (y - eye)
    return {
        "tag": (x, y),
        "at_rear_wall": hit,
        "pass": open_between(hit, s["sl0"], s["sl1"]),
    }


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


def vertical_screen(
    title: str,
    x: int,
    bounds: tuple[int, int],
    holes: tuple[tuple[int, int], ...],
    key_pairs: tuple[tuple[str, str], ...],
) -> Plate:
    low, high = bounds
    p = OpticalSurvey(title + f" / X={x}", (x - 5, x + 5, low, high), theme="slate")
    edge = low + 0.18
    for (start, end), (k1, k2) in zip(holes, key_pairs, strict=True):
        p.wall((x, edge), (x, start), STEEL, height=0.38)
        p.witness(k1, (x, start), y=k1, color=IVORY)
        p.witness(k2, (x, end), y=k2, color=IVORY)
        edge = end
    p.wall((x, edge), (x, high - 0.18), STEEL, height=0.38)
    return p.plate


def spare() -> Plate:
    p = OpticalSurvey("CAPPED GUIDE / BENCH FIXTURE", (0, 10, 0, 6), theme="linen")
    p.rect((2.9, 2.7), (1.5, 2.5), WOOD, height=0.51)
    p.rect((6.4, 2.7), (1.5, 2.5), STEEL, height=0.32)
    p.rail((3, 2.7), (7.3, 2.7), RUST, width=0.21)
    p.text((5, 0.65), "Solid dust plug")
    return p.plate


def plates(s: State) -> list[Plate]:
    guides = []
    for i in ("1", "2"):
        p = OpticalSurvey(
            "SIGHTING GUIDE " + i + " / COMMON XY", (-2, 7, -9, 15), theme="slate"
        )
        ey, gy = s["cam" + i], s["guide" + i]
        p.accent((0, ey), CREAM, radius=0.26)
        p.witness("cam" + i, (0, ey), y="cam" + i, label="Sight datum")
        for offset in (-0.64, 0.64):
            p.wall((4, gy + offset - 0.24), (4, gy + offset + 0.24), STEEL, height=0.32)
        p.witness("guide" + i, (4, gy), y="guide" + i, label="Guide center")
        p.text((2.7, -7.8), "EYE X=0  |  GUIDE X=4")
        guides.append(p.plate)
    slot = vertical_screen(
        "INSTALLED VIEWING WALL", 6, (-4, 9), ((s["sl0"], s["sl1"]),), (("sl0", "sl1"),)
    )
    eyes = stations("STATION EYES / ALL AT X=0", s, "eye", (-12, 10))
    return [*guides, slot, eyes, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
