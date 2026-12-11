"""Dressed orthographic source surveys for the frozen spatial case."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    TEAL,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "projected_bands_overlap"
QUERY = "room_projected_bands_overlap"
TITLE = "Projected overlap with unequal apparent widths"
QUESTION = "From which marked positions would the amber band project wider than the teal band and overlap it horizontally in the image? Compare their full outlines as if photographed one at a time, on a sufficiently wide image plane. Aim the camera parallel to the floor arrows. Choose all that apply."
OPTIONS = {c: f"Station {c}" for c in "ABCD"}


NAMES = ("nx", "n0", "n1", "fx", "f0", "f1", *(f"{c}{v}" for c in "ABCD" for v in "xy"))
BASE = dict(zip(NAMES, (6, 0, 3, 10, 3, 9, 0, 0, 3, 0, 1, 12, -2, -1), strict=True))
TWIN = BASE | {"fx": 8}
CONTROLS = {"closer_amber_band": (TWIN, "ABD")}


def answer(s: dict[str, int]) -> str:
    result = ""
    for c in "ABCD":
        x, y = (s[c + v] for v in "xy")
        a, b = (Fraction(s[k] - y, s["nx"] - x) for k in ("n0", "n1"))
        g, h = (Fraction(s[k] - y, s["fx"] - x) for k in ("f0", "f1"))
        if h - g > b - a and max(a, g) < min(b, h):
            result += c
    return result


def eyes(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Four fixed camera mounts and common optical heading",
        (-4, 7, -4, 14),
        theme="clay",
    )
    obs.axis("x", -4, 7)
    obs.axis("y", -4, 14)
    for c, co in zip("ABCD", COLORS, strict=True):
        x, y = (s[c + v] for v in "xy")
        obs.arrow((x, y), (x + 1.31, y), TEAL)
        obs.mark(c, (x, y), color=co, label=c, z=0.52)
        obs.read(c + "x", c, "x", x)
        obs.read(c + "y", c, "y", y)
    obs.text((2, 8), "SAME LENS / PARALLEL OPTICAL HEADING")
    return obs.plate


def panel(s: dict[str, int], near: bool) -> Plate:
    tag = "n" if near else "f"
    x, a, b = (s[tag + k] for k in "x01")
    col = TEAL if near else BRASS
    obs = Survey(
        "Teal band installed front" if near else "Amber band installed back",
        (3, 12, -2, 11),
        theme="limestone" if near else "slate",
    )
    obs.axis("x", 3, 12)
    obs.axis("y", -2, 11)
    obs.wall((x, a), (x, b), col, thickness=0.18, height=0.66)
    for k, y in zip("01", (a, b), strict=True):
        f = tag + k
        obs.mark(f, (x, y), color=IVORY, z=0.94)
        obs.read(f, f, "y", y)
    obs.read(tag + "x", tag + "0", "x", x)
    obs.text((5.35, 10), "TEAL WORKING BAND" if near else "AMBER WORKING BAND")
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            eyes(worlds[v]),
            panel(worlds[v], True),
            panel(worlds[v], False),
            spare(),
        ],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Amber-painted spare banner at its maintenance hook",
        (-3, 9, -4, 4),
        theme="slate",
    )
    obs.rect((2.6, 0), (6.1, 1.7), BRASS, height=0.38)
    obs.mark("round0", (0, 0), color=RUST, z=0.65)
    obs.mark("round1", (5.4, 0), color=RUST, z=0.65)
    obs.text((2.8, -2.5), "ROUND HOLE SPARE / WORKSTAND")
    return obs.plate
