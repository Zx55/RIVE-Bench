"""Dressed orthographic source surveys for the frozen spatial case."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "opposed_shutter_double_glimpse"
QUERY = "room_opposed_shutter_double_glimpse"
TITLE = "Two glimpses during opposed shutter travel"
QUESTION = "Which tag centers are visible for exactly two separate stretches of positive length while both shutters move from START to STOP? Keep your eye on the witness mark. The belt moves the shutters together at equal speed in the shown directions. Choose all that apply."
OPTIONS = {c: f"Tag {c}" for c in "ABCD"}


NAMES = ("n0", "n1", "n2", "n3", "f0", "f1", "f2", "f3", "stop", *"ABCD")
BASE = dict(zip(NAMES, (-12, -8, -6, 0, -2, 0, 2, 10, 10, -6, -12, 5, -2), strict=True))
TWIN = BASE | {"f0": -15, "f1": -9}
CONTROLS = {"changed_far_slats": (TWIN, "D")}
HALF_SLAB = Fraction(33, 200)


def open_windows(state: dict[str, int], tag: str) -> list[tuple[Fraction, Fraction]]:
    slope = Fraction(state[tag], 12)
    near = sorted(slope * (4 + d) for d in (-HALF_SLAB, HALF_SLAB))
    far = sorted(slope * (8 + d) for d in (-HALF_SLAB, HALF_SLAB))
    windows = []
    for j in (0, 2):
        for q in (0, 2):
            start = max(
                Fraction(0), near[1] - state[f"n{j + 1}"], state[f"f{q}"] - far[0]
            )
            end = min(
                Fraction(state["stop"]),
                near[0] - state[f"n{j}"],
                state[f"f{q + 1}"] - far[1],
            )
            if start < end:
                windows.append((start, end))
    return sorted(windows)


def answer(state: dict[str, int]) -> str:
    return "".join(tag for tag in "ABCD" if len(open_windows(state, tag)) == 2)


def sight(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Witness position, plane stops, and tags", (-2, 14, -13, 10), theme="linen"
    )
    obs.axis("x", -2, 14)
    obs.axis("y", -13, 10)
    obs.mark("witness", (0, 0), color=BRASS, label="EYE", z=0.56)
    for x, caption in ((4, "NEAR"), (8, "FAR")):
        obs.segment((x, -12), (x, 9), STEEL, width=0.06, height=0.29)
        obs.text((x, 8.8), caption)
    for c, col in zip("ABCD", COLORS, strict=True):
        obs.mark(c, (12, s[c]), color=col, label=c, z=0.65)
        obs.read(c, c, "y", s[c])
    obs.text((11.8, 8.85), "TAG RAIL X=12")
    return obs.plate


def shutter(s: dict[str, int], near: bool) -> Plate:
    k = "n" if near else "f"
    x = 4 if near else 8
    a, b, c, d = (s[k + str(i)] for i in range(4))
    obs = Survey(
        "Near shutter at START" if near else "Far shutter at START",
        (-2, 11, -19, 20),
        theme="clay" if near else "slate",
    )
    obs.axis("y", -19, 20)
    for lo, hi in ((-23, a), (b, c), (d, 23)):
        obs.wall(
            (x, lo),
            (x, hi),
            WOOD,
            thickness=float(2 * HALF_SLAB) * obs.scale,
            height=0.64,
        )
    for i, y in enumerate((a, b, c, d)):
        name = k + str(i)
        obs.mark(name, (x, y), color=BRASS, z=0.93)
        obs.read(name, name, "y", y)
    obs.arrow((x - 2, 15), (x - 2, 20), TEAL) if near else obs.arrow(
        (x - 2, 20), (x - 2, 15), TEAL
    )
    obs.text((x + 4.5, 16), f"AXIS X={x}", size=0.32)
    return obs.plate


def stop(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Common closed belt and exact travel stop", (-2, 13, -5, 6), theme="limestone"
    )
    obs.axis("x", -2, 13)
    obs.segment((0, 1.4), (s["stop"], 1.4), STEEL, width=0.33, height=0.36)
    obs.mark("start", (0, 1.4), color=TEAL, label="START", z=0.62)
    obs.mark("stop", (s["stop"], 1.4), color=RUST, label="STOP", z=0.62)
    obs.read("stop", "stop", "x", s["stop"])
    obs.segment((0, -1.4), (s["stop"], -1.4), WOOD, width=0.26, height=0.36)
    obs.text((4.4, -3), "ONE BELT / SAME TRAVEL")
    return obs.plate


def geometry() -> Record:
    w = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        w,
        lambda v: [
            sight(w[v]),
            shutter(w[v], True),
            shutter(w[v], False),
            stop(w[v]),
            spare(),
        ],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Loose trial slat on the adjacent maintenance bench",
        (-3, 10, -4, 5),
        theme="linen",
    )
    for a, b in ((-2, -0.7), (0.5, 2.1), (3, 5)):
        obs.wall((2, a), (2, b), RUST, height=0.55)
    obs.mark("red_cap", (2.38, 4.2), color=RUST, z=0.83, label="RED CAP")
    obs.text((4.1, -3.2), "DISCONNECTED TRIAL")
    return obs.plate
