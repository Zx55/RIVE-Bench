"""A physical two-height terrace and a point-source rectangle with an opaque post."""

from fractions import Fraction as Q
from itertools import pairwise

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "folded_wall_projector"
CORE = (1, 2, 3, 4)
ROLES = {
    1: "Actual cast footprint on the registered test card",
    2: "Gobo width and test card depth",
    3: "The four tape paths along the folded surface",
    4: "Finite opaque post beside the projector",
    5: "Disconnected spare spotlight",
}
OPTIONS = {c: f"Tape {c}" for c in "ABCD"}


def geometry() -> Record:
    b = {
        "card": 4000,
        "gobo": [2000, 1160],
        "post": [4970, 5030, 1000, 1700],
        "tape_half": 30,
        "paths": [
            [[8000, -3400], [12000, -5050]],
            [[8000, -1000], [12000, -300]],
            [[8000, 800], [8000, 3100], [12000, 4600]],
            [[8000, 2810], [12000, 3890]],
        ],
    }
    return {
        "worlds": {"base": b | {"lamp": 0}, "twin": b | {"lamp": -1400}},
        "core": list(CORE),
        "controls": {},
    }


def margins(w, *, points_only=False):
    proj = w["lamp"]
    gate, half = w["gobo"]
    left, right, lo, hi = w["post"]
    result = []
    for tape in w["paths"]:
        segments = [(p, p) for p in tape] if points_only else pairwise(tape)
        values = []
        for a, b in segments:
            points = [
                (x, y + sign * w["tape_half"]) for x, y in (a, b) for sign in (-1, 1)
            ]
            beam = [Q((x - proj) * half, gate - proj) - abs(y) for x, y in points]
            cast = [
                Q((d - proj) * y, x - proj) for x, y in points for d in (left, right)
            ]
            values.append(min(*beam, max(lo - max(cast), min(cast) - hi)))
        result.append(min(values))
    return result


def answer(w):
    return "".join(c for c, m in zip("ABCD", margins(w), strict=True) if m > 0)


def view(i):
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
