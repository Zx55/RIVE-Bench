"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from typing import Any

from spatial_benchmark.dataset.authoring.optics_survey import (
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.room_survey import STONE
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "registered_parallax_order_reversal"
TITLE = "Registered Parallax Order Reversal"
QUERY = CASE_ID
QUESTION = "In which tests can you see both markers in both views, with their left-to-right order reversed between the two stops? Use the camera-height section and the indicated aim. Select all that apply."
OPTIONS = {"A": "Pair A", "B": "Pair B", "C": "Pair C", "D": "Pair D"}

State = dict[str, int]
BASE = {
    "near": 6,
    "far": 12,
    "screen": 3,
    "gap0": -8,
    "gap1": 8,
    "shift": 3,
    "redA": 7,
    "ivoryA": 0,
    "eye0A": -12,
    "eye1A": -16,
    "redB": -6,
    "ivoryB": -16,
    "eye0B": 15,
    "eye1B": -2,
    "redC": 6,
    "ivoryC": 15,
    "eye0C": -1,
    "eye1C": -15,
    "redD": -6,
    "ivoryD": -8,
    "eye0D": 4,
    "eye1D": -4,
}
TWIN = BASE | {"gap1": 11}
CONTROLS = {
    "without_1": (BASE | {"redD": -4}, "CD"),
    "without_2": (BASE | {"ivoryD": -12}, "CD"),
    "without_3": (BASE | {"eye0B": 11}, "BC"),
    "without_4": (BASE | {"far": 10}, "BC"),
    "without_5": (BASE | {"gap1": 11}, "BC"),
    "paired": (BASE | {"gap1": 11}, "BC"),
}


def value(s: State, c: str, *keys: str) -> tuple[int, ...]:
    return tuple(s[k + c] for k in keys)


def open_between(x: F, lo: int, hi: int) -> bool:
    return lo < x < hi


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    """Signed separation across two views requires independent occluder checks."""
    a, b, x, y = value(s, c, "red", "ivory", "eye0", "eye1")
    if omit != "unregistered_rail":
        x, y = x + s["shift"], y + s["shift"]
    # x/y are the lateral eye positions. Red/ivory lie at two different depths.
    v0 = F(a - x, s["near"]) - F(b - x, s["far"])
    v1 = F(a - y, s["near"]) - F(b - y, s["far"])
    cross = v0 * v1 < 0
    first = x + s["screen"] * F(a - x, s["near"])
    second = y + s["screen"] * F(a - y, s["near"])
    ivory = tuple(e + s["screen"] * F(b - e, s["far"]) for e in (x, y))
    visible = all(
        open_between(p, s["gap0"], s["gap1"]) for p in (first, second, *ivory)
    )
    return {
        "relative": (v0, v1),
        "screen_hits": (first, second, *ivory),
        "pass": cross and (visible or omit == "order_only"),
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
    p = OpticalSurvey("CARRIAGE STOP TEST BLOCK", (0, 10, 0, 6), theme="linen")
    p.rail((1.7, 4.5), (8.5, 3.5), STEEL, width=0.27)
    p.rect((2.9, 4.4), (0.7, 0.75), TEAL, height=0.25)
    p.rect((7.3, 3.7), (1.0, 0.75), RUST, height=0.25)
    p.rect((6.4, 2.1), (1.7, 0.59), WOOD, height=0.2)
    p.text((5, 0.65), "Local setup off its dowel")
    return p.plate


def plates(s: State) -> list[Plate]:
    near = stations("ROUND TARGET RAIL AT X=6", s, "red", (-9, 10))
    far = stations("SQUARE TARGET RAIL AT X=12", s, "ivory", (-18, 17), square=True)
    rail = OpticalSurvey(
        "CAMERA STOPS / LOCAL DOWEL ZERO", (-18, 18, -1, 10), theme="slate"
    )
    for i, c in enumerate("ABCD"):
        y = 1.6 + 2 * i
        rail.rail((-16.7, y), (16.7, y), STEEL, width=0.10)
        rail.text((-16.8, y + 0.43), c)
        for suffix, h, z, label in (("0", 0.32, TEAL, "I"), ("1", -0.32, IVORY, "II")):
            pos = s["eye" + suffix + c]
            rail.witness(
                "eye" + suffix + c,
                (pos, y + h),
                x="eye" + suffix + c,
                color=z,
                label=label,
                offset=(0.42, 0.07),
            )
    rail.text((1, 9.0), "STOP I THEN II  |  SAME AIM")

    datum = OpticalSurvey("CAMERA DOWEL REGISTRATION / WORKING PLAN", (-3, 15, -7, 8))
    datum.rail((0, -1), (0, 7), STEEL, width=0.14)
    datum.witness("shift", (0, s["shift"]), y="shift", label="Local zero on Y ruler")
    datum.arrow((0, -3), (2.2, -3), TEAL)
    datum.text((1, -4), "Forward aim along +X")
    for key, label in (
        ("screen", "Wall"),
        ("near", "Round rail"),
        ("far", "Square rail"),
    ):
        x = s[key]
        datum.rail((x, -0.5), (x, 1.5), STEEL, width=0.15)
        datum.witness(key, (x, 1), x=key, label=label)
    opening = vertical_screen(
        "FIXED WALL SLOT", 3, (-11, 13), ((s["gap0"], s["gap1"]),), (("gap0", "gap1"),)
    )
    return [near, far, rail.plate, datum.plate, opening, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
