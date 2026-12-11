"""Rigging bay supports and sample widths for the perspective-width query."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "banner_lens_width"
CORE = (1, 2)
ROLES = {
    1: "Square-on fabric cutting rack",
    2: "Rigging bay and occupied camera socket",
    3: "Unused camera equipment",
}
WIDTHS = (4500, 2625, 3000, 4200)
DEPTHS = (8000, 4000, 6000, 11000)
LATERAL = (-8400, -1600, 3400, 11700)
OPTIONS = {c: f"Banner {c}" for c in "ABCD"}


def geometry() -> Record:
    worlds = {
        v: {
            "eye": s,
            "widths": list(WIDTHS),
            "depths": list(DEPTHS),
            "lateral": list(LATERAL),
        }
        for v, s in (("base", 0), ("twin", -4000))
    }
    return {"core": list(CORE), "controls": {}, "worlds": worlds}


def answer(w: Record) -> str:
    widths = [
        Fraction(a, x - w["eye"]) for a, x in zip(w["widths"], w["depths"], strict=True)
    ]
    intervals = sorted(
        (
            (
                Fraction(2 * y - a, 2 * (x - w["eye"])),
                Fraction(2 * y + a, 2 * (x - w["eye"])),
            )
            for a, x, y in zip(w["widths"], w["depths"], w["lateral"], strict=True)
        )
    )
    assert all(a[1] < b[0] for a, b in zip(intervals, intervals[1:]))
    return "ABCD"[widths.index(max(widths))]


def view(i: int) -> View:
    return View(i, ROLES[i], (-1, 0, 1), (2, 0, 1), 30, f"v{i}")
