"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    IVORY,
    SILVER,
    STEEL,
    TEAL,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "return_through_perforated_screen"
TITLE = "Return Through Perforated Screen"
QUERY = CASE_ID
QUESTION = "For which eye–label pairs can you see the label after one reflection in the installed mirror? Keep both rays through the screen at the height of the slots. Select all that apply."
OPTIONS = {"A": "Pair A", "B": "Pair B", "C": "Pair C", "D": "Pair D"}

State = dict[str, int]
BASE = {
    "a0": -7,
    "a1": -3,
    "b0": 3,
    "b1": 7,
    "eyeA": 11,
    "tagA": -15,
    "eyeB": -9,
    "tagB": 11,
    "eyeC": -1,
    "tagC": -5,
    "eyeD": -10,
    "tagD": 10,
    "mirx": 8,
    "mirror0": -15,
    "mirror1": 15,
}
TWIN = BASE | {"a0": -12}
CONTROLS = {
    "without_1": (BASE | {"eyeB": -7}, "D"),
    "without_2": (BASE | {"tagB": 13}, "D"),
    "without_3": (BASE | {"a0": -12}, "ABD"),
    "without_4": (BASE | {"mirx": 6}, "D"),
    "paired": (BASE | {"a0": -12}, "ABD"),
}


def value(s: State, c: str, *keys: str) -> tuple[int, ...]:
    return tuple(s[k + c] for k in keys)


def open_between(x: F, lo: int, hi: int) -> bool:
    return lo < x < hi


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    """One vertical mirror, two traversals of a finite perforated screen."""
    eye, target = value(s, c, "eye", "tag")
    t = F(4, 2 * s["mirx"])
    outbound = (1 - t) * eye + t * target
    inbound = t * eye + (1 - t) * target
    reflection = F(eye + target, 2)
    holes = ((s["a0"], s["a1"]), (s["b0"], s["b1"]))
    going = any(open_between(outbound, lo, hi) for lo, hi in holes)
    coming = any(open_between(inbound, lo, hi) for lo, hi in holes)
    return {
        "slot_hits": (outbound, inbound),
        "reflection": reflection,
        "pass": open_between(reflection, s["mirror0"], s["mirror1"])
        and (going or omit == "return_only")
        and (coming or omit == "outbound_only"),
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
    p = OpticalSurvey("ROUND-PIN PRACTICE PANEL", (0, 10, 0, 6), theme="linen")
    p.wall((5, 1.8), (5, 2.6), STEEL, height=0.34)
    p.wall((5, 3.3), (5, 3.7), STEEL, height=0.34)
    p.wall((5, 4.6), (5, 5.2), STEEL, height=0.34)
    p.accent((4.5, 2), IVORY, radius=0.15)
    p.accent((4.5, 5), IVORY, radius=0.15)
    p.text((5, 0.65), "Side-storage aperture sample")
    return p.plate


def plates(s: State) -> list[Plate]:
    eyes = stations("OBSERVER BANK AT X=0", s, "eye", (-16, 16))
    labels = stations("LABEL BANK AT X=0", s, "tag", (-16, 16))
    slot = vertical_screen(
        "INSTALLED PERFORATED SCREEN",
        4,
        (-15, 15),
        ((s["a0"], s["a1"]), (s["b0"], s["b1"])),
        (("a0", "a1"), ("b0", "b1")),
    )
    m = OpticalSurvey(
        "INSTALLED MIRROR / SHARED XY PLAN", (-1, 14, -17, 17), theme="slate"
    )
    x = s["mirx"]
    m.wall((x, s["mirror0"]), (x, s["mirror1"]), SILVER, height=0.39)
    m.witness("mirror0", (x, s["mirror0"]), y="mirror0")
    m.witness("mirror1", (x, s["mirror1"]), y="mirror1")
    m.witness("mirx", (x, 1), x="mirx", label="Mirror plane")
    m.arrow((x - 0.3, -14), (x - 3.7, -14), TEAL)
    return [eyes, labels, slot, m.plate, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
