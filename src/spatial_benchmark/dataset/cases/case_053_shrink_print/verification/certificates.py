"""Exact homogeneous integer comparison for affine images of planar discs."""

from fractions import Fraction
from math import ceil, floor, cos, isqrt, radians, sin
from typing import TypeAlias

from spatial_benchmark.dataset.cases.case_053_shrink_print.geometry import Record

Interval: TypeAlias = list[int]
K = 1_000_000
MM = 1000
NAMES = "ABCD"


def plus(a: Interval, b: Interval) -> Interval:
    return [a[0] + b[0], a[1] + b[1]]


def minus(a: Interval, b: Interval) -> Interval:
    return [a[0] - b[1], a[1] - b[0]]


def product(a: Interval, b: Interval) -> Interval:
    c = [x * y for x in a for y in b]
    return [min(c), max(c)]


def scale(a: Interval, k: int) -> Interval:
    return [k * a[0], k * a[1]]


def compare(case: Record) -> Record:
    outcomes = {}
    fx, fy = case["factors"]
    for letter in NAMES:
        node = case["spatial"][letter]
        r = node["radius"]
        x, y = (
            minus(product(f, q), scale(c, K))
            for f, q, c in zip((fx, fy), node["dot"], node["panel"], strict=True)
        )
        sides = []
        for (u, v), h in node["normals"]:
            available = minus(scale(h, K * K), plus(product(x, u), product(y, v)))
            support_x = product(product(r, fx), u)
            support_y = product(product(r, fy), v)
            support_sq = plus(
                product(support_x, support_x), product(support_y, support_y)
            )
            distance_sq = product(available, available)
            front = available[0] >= 0 and support_sq[1] <= distance_sq[0]
            out = available[1] < 0 or distance_sq[1] < support_sq[0]
            sides.append(
                {
                    "in": front,
                    "out": out,
                    "available_um": [a / (K * K) for a in available],
                    "support_squared_um2": [a / (K**4) for a in support_sq],
                    "positive_side_clearance_mm": (
                        available[0] - isqrt(max(0, support_sq[1])) - 1
                    )
                    / (K * K * MM),
                    "outside_clearance_mm": (
                        isqrt(max(0, support_sq[0])) - available[1]
                    )
                    / (K * K * MM),
                }
            )
        inlier, outlier = all(s["in"] for s in sides), any(s["out"] for s in sides)
        if inlier == outlier:
            raise ValueError(
                f"Retained source bands straddle the boundary for {letter}. {sides}"
            )
        outcomes[letter] = {"contained": inlier, "sides": sides}
    return {
        "answer": "".join(a for a, r in outcomes.items() if r["contained"]),
        "verdicts": outcomes,
    }


def bound(n: float, e: float, k: int) -> Interval:
    return [floor((n - e) * k), ceil((n + e) * k)]


def source_bands(read: Record, allowance: int) -> Record:
    print_role = read["3"]
    dots = print_role["observed"]
    result = {
        "factors": [read[key]["factors_ppm"] for key in ("1", "2")],
        "spatial": {},
    }
    # Each direction is fitted over two long opposed stems. Simultaneous
    # pixel-fit bias at the two ends permits a common fractional rotation
    # of half a degree. Both endpoint-fitted rules constrain the scale.
    direction = radians(0.45 if allowance == 3 else 0.31)
    fractional = 0.0021 if allowance == 3 else 0.0015
    for role in ("4", "5"):
        plate_role = read[role]
        px = plate_role["frame"]["scale_px_per_mm"]
        film_px = print_role["frame"]["scale_px_per_mm"]
        for k, p in plate_role["observed"].items():
            ink = dots[k]

            def center_bounds(p: list[float], pixel_budget: float) -> list[Interval]:
                absolute = [abs(x) for x in p]
                errs = [
                    pixel_budget
                    + (1 + fractional)
                    * (here * (1 - cos(direction)) + other * sin(direction))
                    + here * fractional
                    for here, other in (absolute, absolute[::-1])
                ]
                return [bound(x, err, MM) for x, err in zip(p, errs, strict=True)]

            r = ink["radius_mm"]
            sides = []
            for edge in p["sides"]:
                h = edge["half_mm"]
                h_tol = allowance / px + h * fractional
                sides.append(
                    [
                        [
                            bound(w, 0.011 if allowance == 2 else 0.015, K)
                            for w in edge["normal"]
                        ],
                        bound(h, h_tol, MM),
                    ]
                )
            result["spatial"][k] = {
                "dot": center_bounds(ink["center_mm"], 1.45 * allowance / film_px),
                "radius": bound(r, allowance / film_px + 0.6, MM),
                "panel": center_bounds(p["center_mm"], 1.25 * allowance / px),
                "normals": sides,
            }
    return result


def material_coords(a: int, b: int) -> list[Fraction]:
    return [Fraction(4 * a + 3 * b, 5), Fraction(-3 * a + 4 * b, 5)]


def exact_world(node: Record) -> Record:
    trial = {"factors": [Fraction(str(f)) * K for f in node["factors"]], "spatial": {}}
    for label, (x, y, r) in node["dots"].items():
        p = node["plates"][label]
        ax, ay = p["normal"]
        len_sq = ax * ax + ay * ay
        length = isqrt(len_sq)
        if length * length != len_sq:
            raise ValueError("This world proof expects rational unit normals.")
        e = [n * K / length for n in material_coords(ax, ay)]
        h = [n * K / length for n in material_coords(-ay, ax)]
        trial["spatial"][label] = {
            "dot": [n * MM for n in material_coords(x, y)],
            "radius": r * MM,
            "panel": [n * MM for n in material_coords(*p["center"])],
            "normals": [
                [n, w * MM]
                for n, w in zip(
                    (e, [-x for x in e], h, [-x for x in h]),
                    (p["half"][0], p["half"][0], p["half"][1], p["half"][1]),
                    strict=True,
                )
            ],
        }
    return trial


def rounded_world(w: Record) -> Record:
    def bracket(n: int | Fraction) -> Interval:
        return [floor(n), ceil(n)]

    out = {"factors": [bracket(x) for x in w["factors"]], "spatial": {}}
    for key, p in w["spatial"].items():
        out["spatial"][key] = {
            "dot": [bracket(a) for a in p["dot"]],
            "radius": bracket(p["radius"]),
            "panel": [bracket(a) for a in p["panel"]],
            "normals": [[[bracket(t) for t in n], bracket(h)] for n, h in p["normals"]],
        }
    return out
