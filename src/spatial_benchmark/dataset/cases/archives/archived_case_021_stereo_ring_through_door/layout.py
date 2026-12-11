"""Two surveyed high piers, one hidden ring, and a finite doorway."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "stereo_ring_through_door"
CORE = (1, 2, 3)
ROLES = {
    1: "Ring from the left high pier",
    2: "Ring from the right high pier",
    3: "Doorway faces and six surveyed viewing positions",
    4: "Separate orange trolley eye",
}
OPTIONS = {c: f"Position {c}" for c in "ABCD"}


def geometry() -> Record:
    b = {
        "high_y": [-2000, 2700],
        "low_y": [-3000, 0, 2000, 4000],
        "glass_x": 4000,
        "portal_x": [2960, 3040],
        "portal_y": [1340, 2470],
        "lens_z": 4800,
        "ring_z": 1600,
    }
    return {
        "worlds": {
            "base": b | {"ring": [8000, 1000]},
            "twin": b | {"ring": [6000, 250], "ring_z": 2400},
        },
        "core": list(CORE),
        "controls": {},
    }


def answer(w):
    d, y = w["ring"]
    lo, hi = w["portal_y"]
    return "".join(
        c
        for c, s in zip("ABCD", w["low_y"], strict=True)
        if all(lo < s + Q(x, d) * (y - s) < hi for x in w["portal_x"])
    )


def view(i):
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
