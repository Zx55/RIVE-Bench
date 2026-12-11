"""Folded floors, connected overflow levels and strict wet/dry mat regions."""

from fractions import Fraction
from typing import TypeAlias

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "folded_tank_connected_mats"
State: TypeAlias = dict[str, int]
LETTERS = "ABCD"
SUFFIXES = ("x0", "x1", "y0", "y1")
NAMES = (
    "bed",
    "riseX",
    "riseY",
    "foldL",
    "foldR",
    "lipL",
    "lipH",
    "sill",
    "activeExit",
    *(c + s for c in LETTERS for s in SUFFIXES),
)
BASE = dict(
    zip(
        NAMES,
        (
            3,
            3,
            6,
            6,
            21,
            6,
            10,
            8,
            1,
            3,
            9,
            4,
            7,
            0,
            3,
            0,
            12,
            15,
            25,
            2,
            5,
            15,
            25,
            8,
            12,
        ),
        strict=True,
    )
)
TWIN = BASE | {"activeExit": -1}
CONTROLS = {
    "steeper_fold": (BASE | {"riseX": 7}, "A"),
    "steeper_y": (BASE | {"riseY": 10}, "B"),
    "higher_live_overflow": (BASE | {"lipL": 9}, "BD"),
    "other_return": (TWIN, "BD"),
    "narrower_mat_a": (BASE | {"Ax0": 9, "Ax1": 10}, "B"),
    "ignore_sill": (BASE | {"sill": 4}, "ABC"),
}


def floor(s: State, c: str, x: int, y: int) -> Fraction:
    valley = s["foldL"] if c in "AB" else s["foldR"]
    return (
        Fraction(s["bed"])
        + Fraction(s["riseX"] * abs(x - valley), 6)
        + Fraction(s["riseY"] * y, 12)
    )


def answer(s: State, *, corners_only: bool = False) -> str:
    level = s["lipL"] if s["activeExit"] > 0 else s["lipH"]
    result = []
    for c in LETTERS:
        if c in "CD" and level <= s["sill"]:
            continue
        x0, x1, y0, y1 = (s[c + key] for key in SUFFIXES)
        fold = s["foldL"] if c in "AB" else s["foldR"]
        sample_x = [x0, x1]
        if not corners_only and x0 < fold < x1:
            sample_x.append(fold)
        heights = [floor(s, c, x, y) for x in sample_x for y in (y0, y1)]
        if min(heights) < level < max(heights):
            result.append(c)
    return "".join(result)


def bed_profile(s: State) -> Plate:
    p = OpticalSurvey(
        "TWO FOLDED BEDS AT Y=0 / X–Z SECTION", (-2, 31, -1, 11), theme="slate"
    )
    datum, rise = s["bed"], s["riseX"]
    for token, color, symbol in (
        ("foldL", TEAL, "LEFT BED"),
        ("foldR", WOOD, "RIGHT BED"),
    ):
        root = s[token]
        p.rail((root - 6, datum + rise), (root, datum), color, width=0.24)
        p.rail((root, datum), (root + 6, datum + rise), color, width=0.24)
        p.text((root, 9), symbol)
        p.witness(
            token, (root, datum), x=token, y="bed" if token == "foldL" else None, z=0.68
        )
    p.witness("bed_edge", (s["foldL"] + 6, datum + rise), y="bedEdge", z=0.68)
    return p.plate


def rise_profile(s: State) -> Plate:
    p = OpticalSurvey(
        "LONGITUDINAL FLOOR / COMMON Y–Z PROFILE", (-2, 15, 0, 16), theme="clay"
    )
    b, h = s["bed"], s["bed"] + s["riseY"]
    p.rail((0, b), (12, h), TEAL, width=0.30)
    for y, z, key in ((0, b, "yLow"), (12, h, "yHigh")):
        p.rail((y, 1), (y, z), WOOD, width=0.18)
        p.witness(key, (y, z), y=key, z=0.79)
    p.text((6, 13), "ALONG EACH FOLD")
    return p.plate


def lips(s: State) -> Plate:
    p = OpticalSurvey(
        "OVERFLOW LIPS AND SPILL SILL / COMMON Z", (-2, 15, -1, 15), theme="slate"
    )
    for x, k, label, color in (
        (1, "lipL", "PORT L", TEAL),
        (6, "lipH", "PORT H", TEAL),
        (11, "sill", "SPILL SILL", STONE_COLOR),
    ):
        z = s[k]
        p.rect((x, (z + 1) / 2), (2.05, z - 1), color, height=0.30)
        p.rail((x - 1, z), (x + 1, z), STEEL, width=0.25)
        p.witness(k, (x, z), y=k, color=BRASS, z=0.82)
        p.text((x, 13), label)
    return p.plate


STONE_COLOR = (145, 139, 128)


def plumbing(s: State) -> Plate:
    p = OpticalSurvey(
        "FITTED RETURN MANIFOLD / TRACE THE FEED", (-2, 13, -4, 4), theme="linen"
    )
    output = 2 if s["activeExit"] > 0 else -2
    for first, dest, elevation in ((-2, output, 0.68), (2, -output, 0.39)):
        p.segment((0, first), (10, dest), STEEL, width=0.20, height=elevation)
        p.rect((0, first), (1.16, 0.83), WOOD, height=0.21)
        p.rect((10, dest), (1.02, 0.67), WOOD, height=0.21)
        along = first + (dest - first) * 0.75
        p.segment(
            (7.3, along - 0.10),
            (7.7, along + 0.10),
            LIGHT,
            width=0.27,
            height=elevation + 0.02,
        )
    p.text((0, -3.32), "FEED")
    p.text((0, 3.21), "SEALED SPARE")
    p.text((10, 3.28), "L")
    p.text((10, -3.28), "H")
    tap = -1 if output > 0 else -2
    p.mark("feed_tap", (2.5, tap), color=BRASS, z=0.8)
    p.read("exitRead", "feed_tap", "y", tap)
    return p.plate


def mat_plan(s: State) -> Plate:
    p = OpticalSurvey(
        "DRY MAT PLAN / FEED BED AND SPILL BED", (-2, 29, -2, 15), theme="limestone"
    )
    for x0, x1, color in ((-0.4, 12.36, TEAL), (13.1, 27.8, STEEL)):
        p.rect(((x0 + x1) / 2, 6), (x1 - x0, 12.82), color, height=0.115)
        for edge in (x0, x1):
            p.rail((edge, -0.41), (edge, 12.42), STEEL, width=0.15)
    p.text((5.5, 13.52), "FEED BED")
    p.text((21, 13.52), "SPILL BED")
    for c, color in zip(LETTERS, COLORS, strict=True):
        x0, x1, y0, y1 = (s[c + k] for k in SUFFIXES)
        p.rect(
            ((x0 + x1) / 2, (y0 + y1) / 2),
            (x1 - x0, y1 - y0),
            color,
            height=0.16,
            foot=0.50,
        )
        p.text(((x0 + x1) / 2, (y0 + y1) / 2), c, size=0.45, z=0.76)
        for i, x, y in (("0", x0, y0), ("1", x1, y1)):
            p.witness(c + i, (x, y), x=c + "x" + i, y=c + "y" + i, z=0.84, color=IVORY)
    return p.plate


def plates(s: State) -> list[Plate]:
    return [
        bed_profile(s),
        rise_profile(s),
        lips(s),
        plumbing(s),
        mat_plan(s),
        spare_plate(
            "UNCONNECTED SPARE WASH TRAY", "No return or spill fitting", fixture="rack"
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda v: plates(worlds[v]), answer)
