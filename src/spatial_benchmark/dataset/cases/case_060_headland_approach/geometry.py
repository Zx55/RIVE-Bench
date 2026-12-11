"""Metric plan, omission completions and a conservative coordinate guard."""

from copy import deepcopy
from itertools import pairwise
from json import loads
from math import dist, hypot
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ROLES = ("01", "02", "03", "04", "05")
World = dict[str, Any]
Point = tuple[float, float]
CONTROL_NAMES = {
    "01": "swapped_west_fittings",
    "02": "southwest_walk_bends_away",
    "03": "northeast_walk_keeps_approaching",
    "04": "bell_on_east_post",
    "05": "other_collar_on_west_bank",
}


def configuration() -> World:
    return loads((ROOT / "layout.json").read_text())


def alternative(base: World, role: str) -> World:
    world = deepcopy(base)
    if role == "01":
        world["station"]["collars"][:2] = reversed(world["station"]["collars"][:2])
        world["station"]["bell_station"] = 0
    elif role == "02":
        world["walks"]["A"][-1] = [-5.8, -6.72]
    elif role == "03":
        world["walks"]["D"][-1] = [3.95, 3.45]
    elif role == "04":
        world["station"]["bell_station"] = 2
    elif role == "05":
        world["station"]["bell_station"] = 0
    else:
        raise ValueError(f"Unrecognized omission {role}")
    return world


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


def difference(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def target(world: World) -> Point:
    station = world["station"]
    return (station["post_x"][station["bell_station"]], station["post_y"])


def derivative_band(a: Point, b: Point, t: Point, eps: float) -> tuple[float, float]:
    """Enclose (b-a)·(b-t) with independent coordinate errors up to eps."""
    d, r = difference(b, a), difference(b, t)
    outer = 2 * eps
    terms = [
        [(v + dv) * (w + dw) for dv in (-outer, outer) for dw in (-outer, outer)]
        for v, w in zip(d, r, strict=True)
    ]
    return (sum(map(min, terms)), sum(map(max, terms)))


def evaluate(world: World, eps: float = 0.06) -> World:
    t = target(world)
    records = {}
    answers = []
    endpoint_guess = []
    junction_guess = []
    stable = True

    for label, points in world["walks"].items():
        legs = []
        for a, b in pairwise(map(tuple, points)):
            d = difference(b, a)
            length = hypot(*d)
            f0 = dot(d, difference(a, t))
            f1 = dot(d, difference(b, t))
            foot_t = -f0 / length**2
            foot = tuple(p + foot_t * v for p, v in zip(a, d, strict=True))
            lo, hi = derivative_band(a, b, t, eps)
            legs.append(
                {
                    "start": a,
                    "finish": b,
                    "d_dot_start_minus_target_m2": f0,
                    "d_dot_finish_minus_target_m2": f1,
                    "d_dot_finish_normalized_m": f1 / length,
                    "closest_line_t": foot_t,
                    "closest_line_point": foot,
                    "finish_past_closest_line_point_m": (1 - foot_t) * length,
                    "finish_farther_than_line_foot_m": dist(b, t) - dist(foot, t),
                    "start_distance_m": dist(a, t),
                    "finish_distance_m": dist(b, t),
                    "finish_derivative_half_band_m2": (lo, hi),
                }
            )

        correct = all(leg["d_dot_finish_minus_target_m2"] < 0 for leg in legs)
        proved = (
            all(leg["finish_derivative_half_band_m2"][1] < 0 for leg in legs)
            if correct
            else any(leg["finish_derivative_half_band_m2"][0] > 0 for leg in legs)
        )
        stable &= proved
        if correct:
            answers.append(label)
        if dist(points[-1], t) < dist(points[0], t):
            endpoint_guess.append(label)
        if all(leg["finish_distance_m"] < leg["start_distance_m"] for leg in legs):
            junction_guess.append(label)
        records[label] = {"correct": correct, "guarded": proved, "legs": legs}

    return {
        "target": t,
        "coordinate_guard_m": eps,
        "answer": answers,
        "endpoint_only_heuristic": endpoint_guess,
        "junction_only_heuristic": junction_guess,
        "all_options_guarded": stable,
        "walks": records,
    }
