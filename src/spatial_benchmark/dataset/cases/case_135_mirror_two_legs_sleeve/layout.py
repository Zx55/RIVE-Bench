"""Dressed orthographic source surveys for the frozen spatial case."""

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "mirror_two_legs_sleeve"
QUERY = "room_mirror_two_legs_sleeve"
TITLE = "Two traversals of a sleeve plane"
QUESTION = "From which marked stations can you see the brass tag in the installed mirror? Keep your eyes level with the tag. Choose all that apply."
OPTIONS = {c: f"Station {c}" for c in "ABCD"}


NAMES = ("m0", "m1", "b0", "b1", "tag_y", *"ABCD")
BASE = dict(zip(NAMES, (-8, 5, -6, -2, 0, -9, -4, 4, 10), strict=True))
TWIN = BASE | {"b0": 2, "b1": 5}
CONTROLS = {"translated_sleeve": (TWIN, "AB")}


def answer(s: dict[str, int]) -> str:
    result = ""
    for c in "ABCD":
        y = s[c]
        mirror = 12 * y + 20 * s["tag_y"]
        first = 18 * y + 14 * s["tag_y"]
        second = 6 * y + 26 * s["tag_y"]
        if 16 * s["m0"] < mirror < 16 * s["m1"] and all(
            q < 16 * s["b0"] or 16 * s["b1"] < q for q in (first, second)
        ):
            result += c
    return result


def station(s: dict[str, int]) -> Plate:
    obs = Survey("Brass tag and direct eye positions", (-2, 7, -11, 12), theme="clay")
    obs.axis("x", -2, 7)
    obs.axis("y", -11, 12)
    obs.wall((0, -10), (0, 11), STEEL, thickness=0.10, height=0.22)
    for c, col in zip("ABCD", COLORS, strict=True):
        obs.mark(c, (0, s[c]), color=col, label=c, z=0.55)
        obs.read(c, c, "y", s[c])
    obs.rect((4, s["tag_y"]), (0.6, 0.6), STEEL, height=0.34)
    obs.mark("tag", (4, s["tag_y"]), color=BRASS, label="BRASS TAG / X=4", z=0.74)
    obs.read("tag_y", "tag", "y", s["tag_y"])
    obs.text((4, 9.3), "EYE MARKS ON X=0")
    return obs.plate


def mirror(s: dict[str, int]) -> Plate:
    obs = Survey("Installed silver mirror", (4, 13, -6, 5), theme="limestone")
    obs.axis("x", 4, 13)
    obs.axis("y", -12, 10, values_per_tick=2)
    a, b = (s[k] / 2 for k in ("m0", "m1"))
    obs.wall((10.18, a), (10.18, b), WOOD, thickness=0.29, height=0.56)
    obs.segment((10, a), (10, b), STEEL, width=0.13, height=0.86)
    for k, y in zip(("m0", "m1"), (a, b), strict=True):
        obs.mark(k, (10, y), color=IVORY, z=0.92)
        obs.read(k, k, "y", s[k], ticks=2)
    obs.arrow((9.8, 0), (8, 0), TEAL)
    obs.text((7.4, 1.2), "SILVER AT X=10")
    return obs.plate


def sleeve(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Installed opaque sleeve between mirror and tag", (3, 12, -5, 5), theme="slate"
    )
    obs.axis("x", 3, 12)
    obs.axis("y", -10, 10, values_per_tick=2)
    a, b = (s[k] / 2 for k in ("b0", "b1"))
    obs.wall((7, a), (7, b), RUST, thickness=0.16, height=0.76)
    for k, y in zip(("b0", "b1"), (a, b), strict=True):
        obs.mark(k, (7, y), color=IVORY, z=1.05)
        obs.read(k, k, "y", s[k], ticks=2)
    obs.text((8.85, (a + b) / 2), "OPAQUE / X=7")
    obs.text((5, 4), "TAG SIDE")
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [station(worlds[v]), mirror(worlds[v]), sleeve(worlds[v]), spare()],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Detached sleeve and short trial mirror on the workbench",
        (-4, 8, -4, 5),
        theme="clay",
    )
    obs.wall((1.12, -1.5), (1.12, 2.75), WOOD, height=0.57)
    obs.segment((0.9, -1.5), (0.9, 2.75), STEEL, width=0.15, height=0.81)
    obs.wall((3.5, -1.8), (5.3, -1.8), RUST, height=0.69)
    obs.mark("rust_tag", (5.2, 2.9), color=RUST, label="TRIAL RED TAG", z=0.68)
    obs.text((2.15, -3.05), "SERVICE PARTS / NOT IN SLOT")
    return obs.plate
