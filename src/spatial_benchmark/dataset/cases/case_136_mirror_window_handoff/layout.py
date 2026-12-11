"""Dressed orthographic source surveys for the frozen spatial case."""

from spatial_benchmark.dataset.authoring.room_survey import (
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

CASE_ID = "mirror_window_handoff"
QUERY = "room_mirror_window_handoff"
TITLE = "Walk-wide mirror handoff"
QUESTION = "On which marked walks can you see the green tag in at least one installed mirror for the entire walk? Keep your eyes level with the tag. Switching mirrors is allowed. Choose all that apply."
OPTIONS = {c: f"Walk {c}" for c in "ABCD"}


NAMES = ("lm0", "lm1", "rm0", "rm1", *(f"{c}{i}" for c in "ABCD" for i in range(3)))
BASE = dict(
    zip(NAMES, (-4, 3, 2, 4, 0, -4, 6, 2, 0, 6, -6, 0, 8, 5, -9, -8), strict=True)
)
TWIN = BASE | {"lm1": 2}
CONTROLS = {
    "short_left_face": (TWIN, "BD"),
    "higher_right_start": (BASE | {"rm0": 3}, "BD"),
    "lower_walk_a_start": (BASE | {"A1": -8}, "BD"),
}


def answer(s: dict[str, int]) -> str:
    result = ""
    for c in "ABCD":
        x, lo, hi = (s[c + k] for k in "012")
        a, b = (s[k] * (17 + x) for k in ("lm0", "lm1"))
        d, e = (s[k] * (15 - x) for k in ("rm0", "rm1"))
        if (
            a < 9 * lo
            and 9 * hi < b
            or d < 7 * lo
            and 7 * hi < e
            or 9 * d < 7 * b
            and a < 9 * lo
            and 7 * hi < e
        ):
            result += c
    return result


def walks(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Actual floor positions of the four walks", (-7, 7, -11, 9), theme="clay"
    )
    obs.axis("x", -7, 7)
    obs.axis("y", -11, 9)
    for c, color in zip("ABCD", COLORS, strict=True):
        x, lo, hi = (s[c + k] for k in "012")
        obs.segment((x, lo), (x, hi), color, width=0.11)
        obs.mark(c + "lo", (x, lo), color=color, label=c, z=0.54)
        obs.mark(c + "hi", (x, hi), color=color, z=0.54)
        obs.read(c + "0", c + "lo", "x", x)
        obs.read(c + "1", c + "lo", "y", lo)
        obs.read(c + "2", c + "hi", "y", hi)
    obs.text((0.8, 8.15), "REGISTERED FLOOR TRACKS")
    return obs.plate


def facing(s: dict[str, int], left: bool) -> Plate:
    side = "l" if left else "r"
    x = -8 if left else 8
    a, b = (s[side + "m" + k] for k in "01")
    obs = Survey(
        "Installed left mirror" if left else "Installed right mirror and actual tag",
        (-11, 3, -6, 6) if left else (-2, 11, -6, 6),
        theme="slate" if left else "limestone",
    )
    obs.axis("x", -11 if left else -2, 3 if left else 11)
    obs.axis("y", -6, 6)
    back = x + (-0.19 if left else 0.19)
    obs.wall((back, a), (back, b), WOOD, thickness=0.25, height=0.60)
    obs.segment((x, a), (x, b), STEEL, width=0.11, height=0.88)
    for i, y in enumerate((a, b)):
        k = side + "m" + str(i)
        obs.mark(k, (x, y), color=IVORY, z=0.94)
        obs.read(k, k, "y", y)
    obs.arrow((x, 4.6), (x + (2 if left else -2), 4.6), TEAL)
    obs.text((x + (2.2 if left else -2.2), 5.4), f"INWARD SILVER / X={x:g}")
    if not left:
        obs.mark(
            "green", (1, 0), color=(82, 221, 106), label="GREEN TAG / (1,0)", z=0.68
        )
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            walks(worlds[v]),
            facing(worlds[v], True),
            facing(worlds[v], False),
            spare(),
        ],
        answer,
    )


def spare() -> Plate:
    obs = Survey("Angled countertop mirror", (-4, 7, -5, 5), theme="linen")
    obs.segment((-1.2, -2.1), (2.0, 1.75), WOOD, width=0.33, height=0.46)
    obs.segment((-1.0, -2.12), (2.2, 1.73), STEEL, width=0.09, height=0.68)
    obs.mark("rust_tag", (5.15, 0.7), color=RUST, label="RED TAG", z=0.83)
    obs.text((1.1, -3.5), "COUNTERTOP MOCKUP")
    return obs.plate
