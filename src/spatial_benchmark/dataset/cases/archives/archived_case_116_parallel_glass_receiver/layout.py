"""Parallel cell faces, calibrated Snell ray, launch rail and finite guards."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "parallel_glass_receiver"
CORE = (1, 2, 3)
ROLES = {
    1: "Working cell and pilot witness trace",
    2: "Four parallel source sockets",
    3: "Finite guard and green detector strip",
    4: "Uninstalled spare cell",
}
OPTIONS = {c: f"Beam {c}" for c in "ABCD"}


def geometry() -> Record:
    worlds = {
        v: {
            "air": [3, 4],
            "inside": list(k),
            "entry": 1500,
            "sockets": [100, 1280, 2500, 3680],
            "cell_depth": [2000, 6000],
            "guard": [4900, 8800],
            "guard_depth": [7940, 8060],
            "strip": [6700, 10320],
            "strip_depth": 12000,
        }
        for v, k in (("base", (3, 10)), ("twin", (121, 200)))
    }
    return {"core": list(CORE), "controls": {}, "worlds": worlds}


def target_y(w: Record, x: int, k: int) -> Q:
    m = Q(*w["air"])
    n = Q(*w["inside"])
    a, b = w["cell_depth"]
    return w["sockets"][k] + m * (x - b + a) + n * (b - a)


def answer(w: Record) -> str:
    return "".join(
        c
        for k, c in enumerate("ABCD")
        if all(
            w["guard"][0] < target_y(w, x, k) < w["guard"][1] for x in w["guard_depth"]
        )
        and w["strip"][0] < target_y(w, w["strip_depth"], k) < w["strip"][1]
    )


def view(i: int) -> View:
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
