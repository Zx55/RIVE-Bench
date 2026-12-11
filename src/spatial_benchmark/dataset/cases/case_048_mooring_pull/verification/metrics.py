"""Produce rational world witnesses and bounded Cartesian cone verdicts."""

from fractions import Fraction
from itertools import product
from math import radians, tan, lcm

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_048_mooring_pull.geometry import (
    at,
    cone_results,
    sum_pull,
)

LETTERS = "ABCD"
UNIT = 10000


def exact_direction(angle: float) -> tuple[Fraction, Fraction]:
    half = Fraction(tan(radians(angle / 2))).limit_denominator(10000)
    return (1 - half * half) / (1 + half * half), 2 * half / (1 + half * half)


def world_values(model: Record) -> Record:
    directions = [exact_direction(model["guides"][c]["angle"]) for c in ("red", "teal")]
    scale = lcm(*(v.denominator for point in directions for v in point))
    rays = {}
    for letter, corners in model["cleat_pairs"].items():
        rays[letter] = [
            [round(x * UNIT) for x in at(angle)] for angle, _length in corners
        ]
    return {
        "scale": scale,
        "red": [int(x * UNIT * scale) for x in directions[0]],
        "teal": [int(x * UNIT * scale) for x in directions[1]],
        "weights": model["blocks"],
        "pairs": {
            a: [[x * scale for x in p] for p in pair] for a, pair in rays.items()
        },
        "answer": "".join(cone_results(model, sum_pull(model))["answer"]),
    }


def plus(a: list[int], b: list[int]) -> list[int]:
    return [a[0] + b[0], a[1] + b[1]]


def scaled(a: list[int], count: int) -> list[int]:
    if count <= 0:
        raise ValueError("Only positive hangers are admitted.")
    return [count * a[0], count * a[1]]


def det(a: list[list[int]], b: list[list[int]]) -> list[int]:
    vals = [x * v - y * u for x, y, u, v in product(a[0], a[1], b[0], b[1])]
    return [min(vals), max(vals)]


def certified(facts: Record) -> Record:
    resultant = [
        plus(scaled(r, facts["weights"]["red"]), scaled(t, facts["weights"]["teal"]))
        for r, t in zip(facts["ropes"]["red"], facts["ropes"]["teal"], strict=True)
    ]
    if resultant[1][0] <= 0:
        raise ValueError(
            "The independent bearings do not put the hidden pull under the rear hood."
        )
    records = {}
    answer = []
    for letter, (lower, upper) in facts["pairs"].items():
        orientation = det(lower, upper)
        left = det(lower, resultant)
        right = det(resultant, upper)
        if orientation[0] <= 0:
            raise ValueError("Replacement rays lack a strict signed ordering.")
        if left[0] > 0 and right[0] > 0:
            answer.append(letter)
            proof = "acceptsFromBands"
        elif left[1] < 0:
            proof = "rejectLeft"
        elif right[1] < 0:
            proof = "rejectRight"
        else:
            raise ValueError(
                f"The image-derived interval straddles one option {letter}: {left}, {right}."
            )
        records[letter] = {
            "orientation": orientation,
            "left": left,
            "right": right,
            "lemma": proof,
        }
    return {"result": resultant, "verdicts": records, "answer": "".join(answer)}


def check_witness(facts: Record, world: Record) -> None:
    def check_vector(bands: list[list[int]], vector: list[int]) -> None:
        for (lo, hi), exact in zip(bands, vector, strict=True):
            if not lo * world["scale"] <= exact <= hi * world["scale"]:
                raise ValueError(
                    f"A checked geometric witness lies outside the RGB reading: {bands}, {vector}."
                )

    if facts["weights"] != world["weights"]:
        raise ValueError("Decoded hanging blocks differ from the authored world.")
    for rope in ("red", "teal"):
        check_vector(facts["ropes"][rope], world[rope])
    for letter in LETTERS:
        for band, exact in zip(
            facts["pairs"][letter], world["pairs"][letter], strict=True
        ):
            check_vector(band, exact)
