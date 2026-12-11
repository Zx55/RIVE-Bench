"""The stripe fixture, two badge rail depths and two marked eye sockets."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "parallax_stripe_badges"
CORE = (1, 2, 3)
ROLES = {
    1: "Badge center alignment from the first socket",
    2: "Installed badge rail depths",
    3: "Second socket and finite stripe survey",
    4: "Removed striped panel",
}
READINGS = (-1000, -300, 1100, 2000)
DEPTHS = (8000, 8000, 12000, 12000)
FRONT, BACK = 3980, 4020
STRIPE = (100, 900)
OPTIONS = {c: f"Badge {c}" for c in "ABCD"}


def geometry() -> Record:
    worlds = {
        v: {
            "station": s,
            "readings": list(READINGS),
            "depths": list(DEPTHS),
            "stripe": list(STRIPE),
            "faces": [FRONT, BACK],
        }
        for v, s in (("base", 3000), ("twin", 1500))
    }
    return {"core": list(CORE), "controls": {}, "worlds": worlds}


def margins(w: Record) -> list[Q]:
    lo, hi = w["stripe"]
    result = []
    for reading, depth in zip(w["readings"], w["depths"], strict=True):
        intercepts = [
            w["station"] + Q(x, depth) * (Q(reading * depth, 4000) - w["station"])
            for x in w["faces"]
        ]
        result.append(min(max(intercepts) - lo, hi - min(intercepts)))
    return result


def answer(w: Record) -> str:
    return "".join(c for c, m in zip("ABCD", margins(w), strict=True) if m > 0)


def view(i: int) -> View:
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
