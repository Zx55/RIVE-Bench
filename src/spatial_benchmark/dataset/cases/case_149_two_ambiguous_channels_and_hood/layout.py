"""Measured optical layout and exact case verdict."""

from fractions import Fraction as F
from itertools import product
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
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    layout,
)

CASE_ID = "two_ambiguous_channels_and_hood"
TITLE = "Two Ambiguous Channels And Hood"
QUERY = CASE_ID
QUESTION = "The tag inside the marked outline triggered both detectors along one channel axis each. From which stations can you see it through the installed shutter and wall? Use the section at tag height. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}

State = dict[str, int]
BASE = {
    "one0": -2,
    "one1": 0,
    "two0": 5,
    "two1": 8,
    "bay0": 5,
    "bay1": 9,
    "height0": 4,
    "height1": 8,
    "sl0": 0,
    "sl1": 6,
    "eyeA": -10,
    "eyeB": -3,
    "eyeC": 3,
    "eyeD": 10,
    "shutter_lo": -6,
    "shutter_low_hi": 2,
    "shutter_high_lo": 6,
    "shutter_hi": 10,
}
TWIN = BASE | {"shutter_low_hi": 5}
CONTROLS = {
    "without_1": (BASE | {"one1": 2}, "A"),
    "without_2": (BASE | {"two1": 7}, "ABD"),
    "without_3": (BASE | {"height0": 0, "height1": 2}, "BD"),
    "without_4": (BASE | {"sl0": 3}, "B"),
    "without_5": (BASE | {"eyeB": 1}, "A"),
    "without_6": (TWIN, "ABC"),
}


def open_between(x: F, lo: int, hi: int) -> bool:
    return lo < x < hi


def trace(s: State, c: str, omit: str = "") -> dict[str, Any]:
    """Recover the hood-constrained target before tracing both crossings."""
    candidates = []
    for a, b in product((s["one0"], s["one1"]), (s["two0"], s["two1"])):
        m, n = F(a + 6, 4), F(b - 10, 4)
        if m <= n:
            continue
        x = 16 / (m - n)
        y = -6 + m * x
        if s["bay0"] < x < s["bay1"]:
            candidates.append((x, y))
    good = [(x, y) for x, y in candidates if s["height0"] < y < s["height1"]]
    if omit == "omit_hood":
        good = candidates
    elif omit == "first_channels":
        good = candidates[:1]
    eye = s["eye" + c]
    wall_hits = [eye + F(6, 1) / x * (y - eye) for x, y in good]
    shutter_hits = [eye + F(3, 1) / x * (y - eye) for x, y in good]
    wall_open = all(open_between(h, s["sl0"], s["sl1"]) for h in wall_hits)
    shutter_open = all(
        open_between(h, s["shutter_lo"], s["shutter_low_hi"])
        or open_between(h, s["shutter_high_lo"], s["shutter_hi"])
        for h in shutter_hits
    )

    return {
        "all_intersections": candidates,
        "retained": good,
        "portal_points": wall_hits,
        "shutter_points": shutter_hits,
        "pass": bool(good)
        and (wall_open or omit == "omit_wall")
        and (shutter_open or omit == "omit_shutter"),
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
    *,
    color: tuple[int, int, int] = STEEL,
) -> Plate:
    low, high = bounds
    p = OpticalSurvey(title + f" / X={x}", (x - 5, x + 5, low, high), theme="slate")
    edge = low + 0.18
    for (start, end), (k1, k2) in zip(holes, key_pairs, strict=True):
        p.wall((x, edge), (x, start), color, thickness=0.11, height=0.38)
        p.witness(k1, (x, start), y=k1, color=IVORY)
        p.witness(k2, (x, end), y=k2, color=IVORY)
        edge = end
    p.wall((x, edge), (x, high - 0.18), color, thickness=0.11, height=0.38)
    for y in (low + 0.45, high - 0.45):
        p.rect((x, y), (1.55, 0.46), color, height=0.32)
    return p.plate


def spare() -> Plate:
    p = OpticalSurvey("UNPLUGGED TRAINING HEAD", (0, 10, 0, 6), theme="linen")
    p.rect((5, 3.35), (4.3, 1.8), WOOD, height=0.27)
    p.accent((3.5, 3.3), RUST, radius=0.27)
    p.accent((5.7, 3.3), RUST, radius=0.27)
    p.rail((2, 2), (7.7, 4.9), STEEL, width=0.1)
    p.text((5, 0.65), "Channels capped")
    return p.plate


def plates(s: State) -> list[Plate]:
    detectors = []
    for pos, stem, ey in ((1, "one", -6), (2, "two", 10)):
        d = OpticalSurvey(
            f"DETECTOR {pos} / TWO CHANNELS", (-2, 8, -9, 13), theme="slate"
        )
        d.rect((0, ey), (1, 1.8), STEEL, height=0.32)
        d.accent((0, ey), CREAM, radius=0.19)
        d.witness(f"alarm{pos}", (0, ey), label="Alarm center", offset=(0.68, 0.3))
        for k in "01":
            y = s[stem + k]
            d.rect((4, y), (0.85, 0.76), STONE, height=0.29)
            d.witness(
                stem + k,
                (4, y),
                y=stem + k,
                label=f"Channel {int(k) + 1}",
                offset=(0.49, -0.1),
            )
        d.text((3.5, -8), "ALARM X=0  |  CHANNELS X=4")
        detectors.append(d.plate)
    h = OpticalSurvey("OPEN PLACEMENT HOOD / SHARED XY", (2, 17, -3, 9))
    x0, x1, y0, y1 = s["bay0"], s["bay1"], s["height0"], s["height1"]
    for a, b in [
        ((x0, y0), (x1, y0)),
        ((x1, y0), (x1, y1)),
        ((x1, y1), (x0, y1)),
        ((x0, y1), (x0, y0)),
    ]:
        h.rail(a, b, TEAL, width=0.105)
    h.witness("low", (x0, y0), x="bay0", y="height0")
    h.witness("high", (x1, y1), x="bay1", y="height1")
    h.text(((x0 + x1) / 2, y1 + 0.52), "Tag inside open register", size=0.24)
    slot = vertical_screen(
        "VIEWING WALL / OPEN SLOT",
        6,
        (-4, 10),
        ((s["sl0"], s["sl1"]),),
        (("sl0", "sl1"),),
    )
    eyes = stations("VIEWING STATIONS AT X=0", s, "eye", (-13, 13))
    shutter = vertical_screen(
        "INSTALLED SHUTTER / TWO OPEN SLOTS",
        3,
        (-8, 12),
        (
            (s["shutter_lo"], s["shutter_low_hi"]),
            (s["shutter_high_lo"], s["shutter_hi"]),
        ),
        (
            ("shutter_lo", "shutter_low_hi"),
            ("shutter_high_lo", "shutter_hi"),
        ),
        color=RUST,
    )
    return [*detectors, h.plate, slot, eyes, shutter, spare()]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
