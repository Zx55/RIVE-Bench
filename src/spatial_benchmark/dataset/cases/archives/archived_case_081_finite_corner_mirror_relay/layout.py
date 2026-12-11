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

CASE_ID = "finite_corner_mirror_relay"
QUERY = "room_finite_corner_mirror_relay"
TITLE = "Finite two-bounce corner relay"
QUESTION = "From which stations can you see the yellow label in the two installed mirrors? Trace from the eye to the tall silver strip first and then the brass-framed mirror. Keep your eyes level with the label. Choose all that apply."
OPTIONS = {c: f"Station {c}" for c in "ABCD"}


NAMES = (
    "mx",
    "my",
    "m0",
    "m1",
    "n0",
    "n1",
    "tx",
    "ty",
    *(f"{c}{k}" for c in "ABCD" for k in "xy"),
)
BASE = dict(
    zip(NAMES, (8, 8, 4, 28, 8, 22, 2, 3, 2, -1, 0, -4, 4, -4, 4, -10), strict=True)
)
TWIN = BASE | {"n1": 28}
CONTROLS = {
    "longer_framed_mirror": (TWIN, "ABC"),
    "lower_silver_endpoint": (BASE | {"m0": -4}, "CD"),
    "closer_station_d": (BASE | {"Dy": -6}, "CD"),
}


def answer(s: dict[str, int]) -> str:
    result = ""
    mx, my = s["mx"], s["my"]
    for c in "ABCD":
        x, y = (s[c + k] for k in "xy")
        dx, dy = 2 * mx - s["tx"] - x, 2 * my - s["ty"] - y
        q = (y * dx + (mx - x) * dy) * 4
        r = ((2 * mx - x) * dy - (my - y) * dx) * 4
        if (
            max(x, s["tx"]) < mx
            and max(y, s["ty"]) < my
            and (mx - x) * dy < (my - y) * dx
            and s["m0"] * dx < q < s["m1"] * dx
            and s["n0"] * dy < r < s["n1"] * dy
        ):
            result += c
    return result


def bench(s: dict[str, int]) -> Plate:
    obs = Survey("Four eye marks and yellow label", (-2, 8, -12, 6), theme="clay")
    obs.axis("x", -2, 8)
    obs.axis("y", -12, 6)
    for c, col in zip("ABCD", COLORS, strict=True):
        x, y = (s[c + k] for k in "xy")
        obs.mark(c, (x, y), color=col, label=c, z=0.62)
        obs.read(c + "x", c, "x", x)
        obs.read(c + "y", c, "y", y)
    obs.mark("tag", (s["tx"], s["ty"]), color=BRASS, label="YELLOW LABEL", z=0.81)
    obs.read("tx", "tag", "x", s["tx"])
    obs.read("ty", "tag", "y", s["ty"])
    return obs.plate


def mirror(s: dict[str, int], tall: bool) -> Plate:
    obs = Survey(
        "Tall silver strip" if tall else "Brass-framed silver mirror",
        (4, 10, 0, 10) if tall else (1, 8, 4, 10),
        theme="slate" if tall else "limestone",
    )
    if tall:
        obs.axis("x", 4, 10)
        obs.axis("y", 0, 40, values_per_tick=4)
        x = s["mx"]
        a, b = (s[k] / 4 for k in ("m0", "m1"))
        obs.wall((x + 0.21, a), (x + 0.21, b), WOOD, thickness=0.33, height=0.69)
        obs.segment((x, a), (x, b), STEEL, width=0.13, height=0.86)
        for k, y in zip(("m0", "m1"), (a, b), strict=True):
            obs.mark(k, (x, y), color=IVORY, z=0.94)
            obs.read(k, k, "y", s[k], ticks=4)
        obs.read("mx", "m0", "x", x)
        obs.arrow((x, 8.3), (x - 2, 8.3), TEAL)
        obs.text((6.7, 9.43), "REFLECTS TO THE LEFT")
    else:
        obs.axis("x", 4, 32, values_per_tick=4)
        obs.axis("y", 5, 10)
        y = s["my"]
        a, b = (s[k] / 4 for k in ("n0", "n1"))
        obs.wall((a, y + 0.21), (b, y + 0.21), BRASS, thickness=0.35, height=0.69)
        obs.segment((a, y), (b, y), STEEL, width=0.13, height=0.86)
        for k, x in zip(("n0", "n1"), (a, b), strict=True):
            obs.mark(k, (x, y), color=IVORY, z=0.94)
            obs.read(k, k, "x", s[k], ticks=4)
        obs.read("my", "n0", "y", y)
        obs.arrow((4, y), (4, y - 2), TEAL)
        obs.text((4.5, 4.75), "REFLECTS TOWARD FLOOR MARKS")
    return obs.plate


def geometry() -> Record:
    w = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        w,
        lambda v: [bench(w[v]), mirror(w[v], True), mirror(w[v], False), spare()],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Spare return mirror stored against the worktop", (-3, 9, -4, 5), theme="linen"
    )
    obs.wall((2, -1.4), (2, 3.65), STEEL, height=0.61)
    obs.rect((2.41, 1.15), (0.48, 3.0), TEAL, height=0.71)
    obs.mark("unused", (2.94, 2.9), color=RUST, label="ROUND SERVICE KEY", z=0.91)
    obs.text((3.8, -2.3), "BLUE BACK / STORAGE")
    return obs.plate
