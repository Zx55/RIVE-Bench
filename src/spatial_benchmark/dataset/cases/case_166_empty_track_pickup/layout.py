"""Parked track pickup constrained by a handed cable and empty pockets."""

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "empty_track_pickup"
TITLE = "Empty Track Pickup"
DISPLAY = "ABDC"
BASE = dict(a=-6, b=-2, c=2, d=6, short=2, long=6, phase=1, empty_l=-6, empty_r=6)
TWIN = BASE | {"phase": -1}
CONTROLS = {
    "mirrored_anchor": (TWIN, "B"),
}


def answer(s: dict[str, int]) -> str:
    cable = {s["phase"] * s[key] for key in ("short", "long")}
    stops = cable - {s["empty_l"], s["empty_r"]}
    return "".join(
        sorted(
            display
            for key, display in zip("abcd", DISPLAY, strict=True)
            if s[key] in stops
        )
    )


def trays(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("PICKUP TRACK / TRAYS BELOW", (-8, 8, 0, 7), theme="clay")
    p.rect((0, 4.55), (14.9, 1.51), STEEL, height=0.45)
    p.rect((0, 3.92), (14.9, 0.22), RUST, height=0.28, foot=0.62)
    p.text((0.2, 5.65), "Split key", size=0.28)
    for cy in (4.32, 4.78):
        p.rect((0, cy), (0.24, 0.28), BRASS, height=0.18, foot=0.70)
    for key, display in zip("abcd", DISPLAY, strict=True):
        x = s[key]
        p.rect((x, 2.35), (2.34, 1.64), WOOD, height=0.26)
        p.rect((x, 2.35), (1.92, 1.15), (92, 104, 105), height=0.14, foot=0.49)
        p.witness(key, (x, 2.35), x=key, z=1.18)
        p.text((x, 1.23), display, size=0.33)
    return p.plate


def pulleys(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("REAR CABLE / SHIELDED BRANCHES", (-2, 8, 0, 7), theme="slate")
    p.rect((3.14, 3.52), (8.56, 3.7), STEEL, height=0.26)
    line = (50, 48, 34)
    for key, y in (("short", 4.18), ("long", 2.84)):
        x = s[key]
        p.segment((0.12, y), (x, y), line, width=0.15, height=0.63)
        p.segment((x, y), (x, 5.28), line, width=0.15, height=0.63)
        p.plate.disk(p.xy(x, y), 0.29, BRASS, z=0.65)
        p.plate.disk(p.xy(x, y), 0.14, STEEL, z=0.696)
        p.witness(key, (x, y), x=key, z=1.18)
    p.rect((4.72, 5.28), (5.86, 0.79), WOOD, height=0.52, foot=0.38)
    p.rect((0, 4.18), (0.29, 0.65), BRASS, height=0.31, foot=0.49)
    for y in (2.69, 2.97):
        p.rect((0, y), (0.24, 0.27), BRASS, height=0.25, foot=0.53)
    p.segment((-0.78, 4.18), (0.08, 4.18), line, width=0.16, height=0.63)
    p.segment((-0.78, 2.84), (0.08, 2.84), line, width=0.16, height=0.63)
    p.segment((-0.78, 2.84), (-0.78, 4.18), line, width=0.16, height=0.63)
    p.text((4.22, 6.31), "Pickup hanger hidden by skirt", size=0.31)
    p.text((0.08, 1.72), "Split key", size=0.29, z=0.94)
    return p.plate


def anchor(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("INSTALLED CABLE SIDE ANCHOR", (-4, 4, 0, 6), theme="linen")
    p.rect((0, 3.03), (6.75, 2.37), WOOD, height=0.31)
    p.rail((-3.1, 3.03), (3.1, 3.03), STEEL, width=0.36)
    x = s["phase"]
    for y in (2.76, 3.30):
        p.rect((x, y), (0.48, 0.27), BRASS, height=0.37, foot=0.53)
    p.plate.disk(p.xy(-x, 3.03), 0.25, STEEL, z=0.70)
    p.witness("phase", (x, 3.03), x="phase", color=IVORY, z=1.18)
    p.text((x, 4.5), "Split key", size=0.29)
    p.text((-x, 1.68), "Round pin", size=0.28)
    return p.plate


def shutters(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("OPEN OUTER STOP POCKETS", (-8, 8, 0, 7), theme="slate")
    p.rect((0, 3.49), (14.8, 3.34), (84, 90, 90), height=0.13)
    for key in ("empty_l", "empty_r"):
        x = s[key]
        p.rect((x, 3.5), (2.14, 2.12), (30, 36, 39), height=0.11, foot=0.26)
        for dx in (-0.96, 0.96):
            p.rect((x + dx, 3.55), (0.24, 2.49), STEEL, height=0.55, foot=0.30)
        p.rect((x, 4.58), (2.13, 0.24), STEEL, height=0.55, foot=0.30)
        for dy in (-0.52, 0.12, 0.72):
            p.rail(
                (x - 0.54, 3.5 + dy), (x + 0.55, 3.5 + dy), (79, 105, 110), width=0.095
            )
        p.mark(key, (x, 3.5), color=BRASS, z=0.41)
        p.read(key, key, "x", x)
    p.rect((0, 3.5), (8.92, 2.57), WOOD, height=0.50, foot=0.32)
    for x in (-2, 2):
        p.rect((x, 3.5), (0.26, 0.47), RUST, height=0.15, foot=0.83)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        trays(s),
        pulleys(s),
        anchor(s),
        shutters(s),
        spare_plate("TENSIONER / BENCH SPARE", "Unused bracket", fixture="tray"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
