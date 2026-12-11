"""Sized cabinet footprint and two fitted swept-angle stops."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "rotating_display_width"
CORE = (1, 2, 3, 4)
ROLES = {
    1: "Front cabinet profile",
    2: "End cabinet profile",
    3: "Fitted rotary stop",
    4: "Asymmetric guide limits",
    5: "Uninstalled spare stops",
}
OPTIONS = {c: f"Guide {c}" for c in "ABCD"}


def geometry() -> Record:
    b = {
        "side": [5000, 4000],
        "guides": [[-2560, 5300], [-3650, 3640], [-3600, 3000], [-3610, 3610]],
    }
    return {
        "worlds": {"base": b | {"stop": [0, 4000]}, "twin": b | {"stop": [4000, 650]}},
        "core": list(CORE),
        "controls": {},
    }


def max_squared(w: Record) -> Q:
    width, depth = w["side"]
    x, y = w["stop"]
    return (
        Q(width**2 + depth**2)
        if x * depth <= y * width
        else Q((x * width + y * depth) ** 2, x * x + y * y)
    )


def answer(w: Record) -> str:
    return "".join(
        c
        for c, (left, right) in zip("ABCD", w["guides"], strict=True)
        if left < 0 < right and (2 * min(-left, right)) ** 2 > max_squared(w)
    )


def view(i):
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
