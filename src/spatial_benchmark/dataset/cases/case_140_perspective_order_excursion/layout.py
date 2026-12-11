"""Dressed orthographic source surveys for the frozen spatial case."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    TEAL,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "perspective_order_excursion"
QUERY = "room_perspective_order_excursion"
TITLE = "Projected order leaves and re-enters a walk"
QUESTION = (
    "On which walks does the amber marker start and finish between the blue and "
    "green in horizontal image order, but go outside them in between? "
    "Keep the camera aimed along the arrows. Use a wide image plane. "
    "Track endpoints and marker centers sit on whole grid ticks. "
    "Choose all that apply."
)
OPTIONS = {c: f"Walk {c}" for c in "ABCD"}


NAMES = (
    "ax",
    "ay",
    "bx",
    "by",
    "gx",
    "gy",
    *(f"{c}{i}" for c in "ABCD" for i in range(3)),
)
BASE = dict(
    zip(
        NAMES,
        (8, 0, 5, -3, 12, 8, 0, -19, 0, 1, -5, -1, -2, -22, -4, 2, -23, -1),
        strict=True,
    )
)
TWIN = BASE | {"gy": 12}
CONTROLS = {
    "shorter_walk_a": (BASE | {"A1": -12}, "CD"),
    "deeper_blue_hanger": (BASE | {"bx": 7}, "D"),
    "side_green_hanger": (TWIN, "D"),
}


def answer(s: dict[str, int]) -> str:
    result = ""
    for c in "ABCD":
        x, low, high = (s[c + k] for k in "012")
        a = s["ax"] - x

        def root(group: str) -> Fraction:
            return Fraction(
                s["ay"] * (s[group + "x"] - x) - s[group + "y"] * a,
                s[group + "x"] - s["ax"],
            )

        p, q = sorted((root("b"), root("g")))
        if low < p < q < high:
            result += c
    return result


def tracks(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Four camera tracks and fixed common heading", (-4, 7, -25, 5), theme="clay"
    )
    obs.axis("x", -4, 7)
    obs.axis("y", -25, 5)
    label_offsets = ((0.23, 0.23), (0.0, -0.25), (0.23, 0.23), (0.23, 0.23))
    for c, col, offset in zip("ABCD", COLORS, label_offsets, strict=True):
        x, lo, hi = (s[c + k] for k in "012")
        obs.segment((x, lo), (x, hi), col, width=0.12)
        obs.mark(c + "l", (x, lo), color=col, label=c, label_offset=offset, z=0.55)
        obs.mark(c + "h", (x, hi), color=col, z=0.55)
        obs.read(c + "0", c + "l", "x", x)
        obs.read(c + "1", c + "l", "y", lo)
        obs.read(c + "2", c + "h", "y", hi)
    obs.arrow((-1, 3), (3, 3), TEAL)
    obs.text((0, 1.8), "FIXED CAMERA AIM")
    return obs.plate


def hanger(s: dict[str, int], near: bool) -> Plate:
    obs = Survey(
        "Amber and blue working hangers" if near else "Green working hanger",
        (2, 15, -5, 14),
        theme="limestone" if near else "slate",
    )
    obs.axis("x", 2, 15)
    obs.axis("y", -5, 14)
    pair = (
        (("a", "AMBER", BRASS), ("b", "BLUE", STEEL))
        if near
        else (("g", "GREEN", TEAL),)
    )
    for k, title, color in pair:
        x, y = s[k + "x"], s[k + "y"]
        obs.rect((x, y), (0.63, 0.83), color, height=0.41)
        obs.mark(k, (x, y), color=color, label=title, z=0.83)
        obs.read(k + "x", k, "x", x)
        obs.read(k + "y", k, "y", y)
    obs.text((4.3, 12.8), "WORKING RACK / FLOOR REFERENCE")
    return obs.plate


def geometry() -> Record:
    w = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        w,
        lambda v: [tracks(w[v]), hanger(w[v], True), hanger(w[v], False), spare()],
        answer,
    )


def spare() -> Plate:
    obs = Survey("Retired three-lamp mockup", (-4, 10, -4, 5), theme="slate")
    for j, (x, y) in enumerate(((0, -2), (3, 0), (6, 1.3))):
        obs.rect((x, y), (1.4, 0.74), RUST if j == 1 else STEEL, height=0.64)
        obs.mark(f"cap{j}", (x, y), color=RUST, z=0.92)
    obs.text((3.2, 3.1), "TRIAL LAMPS / ROUND KEYS")
    return obs.plate
