"""Outward rational registration, section signs and feasible control worlds."""

from collections.abc import Iterable, Sequence
from fractions import Fraction
from itertools import product
from math import ceil, floor, lcm

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_043_resin_sections.layout import frac, outline

HEIGHT_SCALE = 1000
WEIGHT_SCALE = 1000000
Band = tuple[Fraction, Fraction]
Coords = tuple[Fraction, Fraction]
Weights = tuple[Fraction, Fraction, Fraction]


def corners(
    raw: Sequence[int | float], *, across_x: bool | None = None
) -> list[Coords]:
    x, X, y, Y = map(frac, raw)
    horizontal = X - x > Y - y if across_x is None else across_x
    if horizontal:
        return [(x, y), (x, Y), (X, y), (X, Y)]
    return [(x, y), (X, y), (x, Y), (X, Y)]


def chart(a: Coords, b: Coords, c: Coords, p: Coords) -> tuple[Fraction, Weights]:
    dx1, dy1 = b[0] - a[0], b[1] - a[1]
    dx2, dy2 = c[0] - a[0], c[1] - a[1]
    px, py = p[0] - a[0], p[1] - a[1]
    det = dx1 * dy2 - dy1 * dx2
    if det <= 0:
        raise ValueError("Source frames must have a consistently positive determinant.")
    wb = (px * dy2 - py * dx2) / det
    wc = (dx1 * py - dy1 * px) / det
    return det, (1 - wb - wc, wb, wc)


def ranges(values: Iterable[Fraction], scale: int) -> list[int]:
    entries = tuple(values)
    return [floor(min(entries) * scale), ceil(max(entries) * scale)]


def widen(band: list[int | float]) -> Band:
    return frac(band[0]), frac(band[1])


def coefficients(
    anchors: Sequence[tuple[Band, Band]],
    points: Sequence[tuple[Band, Band]],
) -> list[Record]:
    # Each ratio is linear-fractional in any single raw coordinate with the
    # other seven fixed, over a positive determinant. Its extrema occur at a
    # corner. The multiaffine determinant is positive throughout if positive
    # at its corners, so no denominator sign change can break this argument.
    frames = list(product(*(list(product(*node)) for node in anchors)))
    result = []
    for xy in points:
        checks = [chart(*frame, p) for frame in frames for p in product(*xy)]
        result.append(
            {
                "weights": [
                    ranges((w[i] for _, w in checks), WEIGHT_SCALE) for i in (0, 1, 2)
                ],
                "min_frame_det": str(min(det for det, _ in checks)),
                "number_of_corners": len(checks),
            }
        )
    return result


def cross_interval(a: list[int], b: list[int]) -> list[int]:
    values = [x * y for x, y in product(a, b)]
    return [min(values), max(values)]


def subtract(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def gap_bounds(
    weights: list[list[int]],
    lower: list[list[int]],
    upper: list[list[int]],
    height: list[int],
) -> list[list[int]]:
    sums = []
    for interval in (
        [subtract(height, v) for v in lower],
        [subtract(v, height) for v in upper],
    ):
        parts = [cross_interval(p, z) for p, z in zip(weights, interval, strict=True)]
        sums.append([sum(lo for lo, _ in parts), sum(hi for _, hi in parts)])
    return sums


def source_record(observations: Record) -> Record:
    lower = [ranges(widen(p["lower"]), HEIGHT_SCALE) for p in observations["ports"]]
    upper = [ranges(widen(p["upper"]), HEIGHT_SCALE) for p in observations["ports"]]
    height = ranges(widen(observations["height"]["interval"]), HEIGHT_SCALE)
    anchors = [
        tuple(map(widen, p["coordinate_intervals"])) for p in observations["anchors"]
    ]
    panels = {}
    answer = []
    for key, outline_observation in observations["panels"].items():
        point_ranges = [tuple(map(widen, p)) for p in outline_observation["points"]]
        elements = coefficients(anchors, point_ranges)
        gaps = [gap_bounds(x["weights"], lower, upper, height) for x in elements]
        verdict = classify(gaps)
        panels[key] = {"vertices": elements, "gaps": gaps, "verdict": verdict}
        if verdict["answer"]:
            answer.append(key)
    return observations | {
        "height_scale": HEIGHT_SCALE,
        "weight_scale": WEIGHT_SCALE,
        "lower": lower,
        "upper": upper,
        "cut": height,
        "panels_bounds": panels,
        "answer": "".join(answer),
    }


def classify(gaps: list[list[list[int]]]) -> Record:
    witness = []
    for side in (0, 1):
        current = gaps[side * 2 : side * 2 + 2]
        for seam in (0, 1):
            if max(p[seam][1] for p in current) < 0:
                return {
                    "answer": False,
                    "side": side,
                    "seam": seam,
                    "margin": -max(p[seam][1] for p in current),
                }
        margins = [min(c[0] for c in p) for p in current]
        witness.append((max(margins), margins.index(max(margins))))
    if min(m for m, _ in witness) <= 0:
        raise ValueError(f"Measured evidence straddles a short side: {gaps}")
    return {
        "answer": True,
        "endpoints": [i for _, i in witness],
        "margin": min(m for m, _ in witness),
    }


def int_values(vals: Sequence[Fraction]) -> tuple[int, list[int]]:
    denominator = lcm(*(value.denominator for value in vals))
    return denominator, [int(value * denominator) for value in vals]


def plane_at(plane: Sequence[int | float], point: Coords) -> Fraction:
    a, b, c = map(frac, plane)
    return a + b * point[0] + c * point[1]


def world_record(layout: Record, name: str) -> Record:
    state = layout["states"][name]
    anchors = [tuple(map(frac, w["xy"])) for w in layout["witnesses"]]
    lower = [plane_at(state["lower"], p) * HEIGHT_SCALE for p in anchors]
    upper = [plane_at(state["upper"], p) * HEIGHT_SCALE for p in anchors]
    cut = frac(state["height"]) * HEIGHT_SCALE
    denominator, heights = int_values([*lower, *upper, cut])
    panels = {}
    result = []
    for letter, box in layout["panel_bounds"].items():
        points = corners(outline(box, state["rotate"]))
        distances = [
            [
                cut - plane_at(state["lower"], p) * HEIGHT_SCALE,
                plane_at(state["upper"], p) * HEIGHT_SCALE - cut,
            ]
            for p in points
        ]
        gaps = [[[v, v] for v in p] for p in distances]
        verdict = classify(gaps)
        weights = [int_values(chart(*anchors, p)[1]) for p in points]
        panels[letter] = {
            "weights": weights,
            "verdict": verdict | {"margin": str(verdict["margin"])},
        }
        if verdict["answer"]:
            result.append(letter)
    boundary = [(frac(x), frac(y)) for x, y in product((0, 12), repeat=2)]
    feasibility = [
        p
        for xy in boundary
        for p in [plane_at(state["lower"], xy), plane_at(state["upper"], xy)]
    ]
    physical = [int_values(chart(*anchors, p)[1]) for p in boundary]
    assert all(
        0 < a < b < 16 for a, b in zip(feasibility[::2], feasibility[1::2], strict=True)
    )
    return {
        "den": denominator,
        "lower": heights[:3],
        "upper": heights[3:6],
        "cut": heights[6],
        "panels": panels,
        "answer": "".join(result),
        "physical": physical,
    }
