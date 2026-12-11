"""Dressed orthographic source surveys for the frozen spatial case."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "sloped_window_majority"
QUERY = "room_sloped_window_majority"
TITLE = "Visibility majority along sloped approaches"
QUESTION = "On which marked sloped walks can you see the white tag for more than half the walk? Each straight walk stays at x=0, with the eye heights shown at its ends. Choose all that apply."
OPTIONS = {c: f"Walk {c}" for c in "ABCD"}


NAMES = (
    "ny0",
    "ny1",
    "nz0",
    "nz1",
    "fy0",
    "fy1",
    "fz0",
    "fz1",
    *(f"{c}{a}{i}" for c in "ABCD" for a in "yz" for i in range(2)),
)
BASE = dict(
    zip(
        NAMES,
        (
            -2,
            8,
            2,
            10,
            -2,
            2,
            9,
            12,
            -6,
            4,
            4,
            8,
            -6,
            -4,
            6,
            16,
            -6,
            -3,
            4,
            6,
            -4,
            -3,
            5,
            8,
        ),
        strict=True,
    )
)
TWIN = BASE | {"nz1": 8}
CONTROLS = {
    "lowered_upper_stop": (TWIN, "C"),
    "different_lateral_path": (BASE | {"Ay1": -3}, "ACD"),
    "different_height_path": (BASE | {"Dz1": 15}, "C"),
    "more_open_near_portal": (BASE | {"ny0": -4, "nz1": 14}, "BCD"),
    "wider_far_portal": (BASE | {"fy1": 6}, "ACD"),
}


def interval(lo: Fraction, hi: Fraction, a: int, b: int) -> tuple[Fraction, Fraction]:
    p = Fraction(lo - a, b - a)
    q = Fraction(hi - a, b - a)
    return min(p, q), max(p, q)


def answer(s: dict[str, int]) -> str:
    yl = max(Fraction(3 * s["ny0"] - 4, 2), 3 * s["fy0"] - 8)
    yh = min(Fraction(3 * s["ny1"] - 4, 2), 3 * s["fy1"] - 8)
    zl = max(Fraction(3 * s["nz0"] - 12, 2), 3 * s["fz0"] - 24)
    zh = min(Fraction(3 * s["nz1"] - 12, 2), 3 * s["fz1"] - 24)
    result = ""
    for c in "ABCD":
        ly, hy = interval(yl, yh, s[c + "y0"], s[c + "y1"])
        lz, hz = interval(zl, zh, s[c + "z0"], s[c + "z1"])
        if min(1, hy, hz) - max(0, ly, lz) > Fraction(1, 2):
            result += c
    return result


def routes(s: dict[str, int], axis: str) -> Plate:
    z = axis == "z"
    low, high = (-1, 9) if z else (-6, 6)
    obs = Survey(
        "Eye height along each straight walk"
        if z
        else "Lateral limits of the four approaches",
        (-2, 13, low, high),
        theme="clay" if z else "slate",
    )
    obs.axis("y", 2 * low, 2 * high, values_per_tick=2)
    for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        x = 3 * i
        a, b = (s[c + axis + k] / 2 for k in "01")
        obs.segment((x, a), (x + 1.4, b), color, width=0.10)
        for k, dx, y in zip("01", (0, 1.4), (a, b), strict=True):
            f = c + axis + k
            obs.mark(f, (x + dx, y), color=color, z=0.58)
            obs.read(f, f, "y", s[f], ticks=2)
        obs.text((x + 0.5, high - 0.44), f"WALK {c}", size=0.34)
    obs.text((5.4, low + 0.48), "EYE HEIGHT / Z" if z else "LATERAL POSITION / Y")
    obs.text((5.4, low + 0.96), "LEFT END = START / RIGHT END = FINISH", size=0.24)
    return obs.plate


def window(s: dict[str, int], near: bool) -> Plate:
    g = "n" if near else "f"
    vals = (g + "y0", g + "y1", g + "z0", g + "z1")
    lo, hi, bot, top = (s[k] / 2 for k in vals)
    obs = Survey(
        "Near partition aperture at X=4" if near else "Far partition aperture at X=8",
        (-5, 8, -1, 8),
        theme="limestone" if near else "linen",
    )
    obs.axis("x", -10, 16, values_per_tick=2)
    obs.axis("y", -2, 16, values_per_tick=2)
    obs.rect(((-5 + lo) / 2, 3.5), (lo + 5, 8.8), WOOD, height=0.35)
    obs.rect(((8 + hi) / 2, 3.5), (8 - hi, 8.8), WOOD, height=0.35)
    obs.rect(((lo + hi) / 2, (-1 + bot) / 2), (hi - lo, bot + 1), WOOD, height=0.35)
    obs.rect(((lo + hi) / 2, (8 + top) / 2), (hi - lo, 8 - top), WOOD, height=0.35)
    for field, at, axis in zip(
        vals,
        (
            (lo, (bot + top) / 2),
            (hi, (bot + top) / 2),
            ((lo + hi) / 2, bot),
            ((lo + hi) / 2, top),
        ),
        "xxyy",
        strict=True,
    ):
        obs.mark(field, at, color=BRASS, z=0.68)
        obs.read(field, field, axis, s[field], ticks=2)
    obs.text((3.4, 7.6), "NEAR PORTAL / X=4" if near else "FAR PORTAL / X=8", z=0.80)
    obs.text((3, 0.0), "HORIZONTAL = Y; HEIGHT = Z", z=0.84)
    if not near:
        obs.mark(
            "white_tag",
            (2, 6),
            color=(240, 236, 202),
            z=0.92,
            label="TAG PROJECTION",
            label_offset=(1.45, 0.20),
        )
        obs.text((3, 0.68), "WHITE TAG AT X=12, Y=2, Z=6", z=0.84)
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            routes(worlds[v], "y"),
            routes(worlds[v], "z"),
            window(worlds[v], True),
            window(worlds[v], False),
            spare(),
        ],
        answer,
    )


def spare() -> Plate:
    obs = Survey("Nearby sample route ramp", (-4, 9, -3, 5), theme="clay")
    obs.segment((-0.5, 0), (5.35, 2.6), STEEL, width=0.7, height=0.43)
    obs.mark("odd0", (-0.5, 0), color=RUST, z=0.62, label="HOLE 1")
    obs.mark("odd1", (5.35, 2.6), color=RUST, z=0.62, label="HOLE 2")
    obs.text((2.8, -1.55), "SAMPLE RAMP / NO EYE STOPS")
    return obs.plate
