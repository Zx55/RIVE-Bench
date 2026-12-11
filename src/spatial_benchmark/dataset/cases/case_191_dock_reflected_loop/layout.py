"""Local reflective shore and registered post heights."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View


CASE_ID = "dock_reflected_loop"
CORE = (1, 2, 3)
ROLES = {
    1: "Original water reflection",
    2: "Mooring base and observation height",
    3: "Tagged rail tops",
    4: "Separate coiled dock line",
}
OPTIONS = {c: f"Rail {c}" for c in "ABCD"}


def geometry() -> Record:
    worlds = {
        v: {
            "eye_height": 2400,
            "water_read": 3200,
            "stem_x": x,
            "rail_tops": [2450, 3600, 5000, 1650],
        }
        for v, x in (("base", 8000), ("twin", 6400))
    }
    return {"worlds": worlds, "core": list(CORE), "controls": {}}


def loop_height(w):
    return w["eye_height"] * (Q(w["stem_x"], w["water_read"]) - 1)


def answer(w: Record) -> str:
    h = loop_height(w)
    return min(zip("ABCD", w["rail_tops"], strict=True), key=lambda t: abs(t[1] - h))[0]


def view(i: int) -> View:
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
