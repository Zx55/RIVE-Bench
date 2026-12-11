"""Directional projection and timed placement of opaque nursery boards."""

from copy import deepcopy
from json import loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ROLES = ("01", "02", "03", "04", "05")
World = dict[str, Any]
Rectangle = list[float]


def configuration() -> World:
    return loads((ROOT / "layout.json").read_text())


def area(r: Rectangle) -> float:
    x0, y0, x1, y1 = r
    return max(x1 - x0, 0) * max(y1 - y0, 0)


def intersection(a: Rectangle, b: Rectangle) -> Rectangle:
    return [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]


def translated(r: Rectangle, offset: list[float]) -> Rectangle:
    return [a + offset[i % 2] for i, a in enumerate(r)]


def pad(r: Rectangle, eps: list[float]) -> Rectangle:
    return [r[0] - eps[0], r[1] - eps[1], r[2] + eps[0], r[3] + eps[1]]


def footprints(w: World) -> list[Rectangle]:
    source = [
        w["upper_board"],
        translated(w["lower_template"], w["lower_seats"][w["occupied_seat"]]),
    ]
    return [
        translated(r, [q * h for q in w["sun_run_per_height"]])
        for r, h in zip(source, w["elevations"], strict=True)
    ]


def pieces(
    r: Rectangle, a: Rectangle, b: Rectangle
) -> tuple[float, float, float, float]:
    first = area(intersection(r, a))
    second = area(intersection(r, b))
    overlap = area(intersection(r, intersection(a, b)))
    return first, second, overlap, first + second - overlap


def evaluate(
    w: World, eps: float = 0.020, sun_guard: float = 0.009, height_error: float = 0.018
) -> World:
    upper, lower = footprints(w)
    shift_eps = [
        [
            eps + sun_guard * (h + height_error) + abs(q) * height_error
            for q in w["sun_run_per_height"]
        ]
        for h in w["elevations"]
    ]
    # The movable board also inherits the measured displacement between stops.
    shift_eps[1][0] += 2 * eps
    inner = [
        pad(r, [-v for v in e]) for r, e in zip((upper, lower), shift_eps, strict=True)
    ]
    outer = [pad(r, e) for r, e in zip((upper, lower), shift_eps, strict=True)]
    out = {}
    for letter, r in w["trays"].items():
        a, b, overlap, both = pieces(r, upper, lower)
        whole = area(r)
        near = pad(r, [-eps, -eps])
        far = pad(r, [eps, eps])
        bounds = [
            pieces(near, *inner)[-1] / area(far),
            pieces(far, *outer)[-1] / area(near),
        ]
        out[letter] = {
            "first_fraction": a / whole,
            "second_fraction": b / whole,
            "overlap_fraction": overlap / whole,
            "union_fraction": both / whole,
            "whole_box": bounds,
            "more_than_half": both * 2 > whole,
            "guard_points": 100
            * (bounds[0] - 0.5 if both * 2 > whole else 0.5 - bounds[1]),
        }
    return {
        "footprints": (upper, lower),
        "answer": "".join(k for k, r in out.items() if r["more_than_half"]),
        "options": out,
        "planar_mark_error_m": eps,
        "sun_slope_error": sun_guard,
        "height_error_m": height_error,
    }


def alternative(w: World, role: str) -> World:
    a = deepcopy(w)
    if role == "01":
        a["sun_run_per_height"] = [-0.05, 0.55]
    elif role == "02":
        a["upper_board"] = [-5.4, -0.9, 2.4, 2.9]
    elif role == "03":
        a["lower_template"] = [-2.2, -1.3, -0.5, 1.2]
    elif role == "04":
        a["occupied_seat"] = 1
    elif role == "05":
        a["trays"]["C"] = translated(a["trays"]["C"], [0, 1.10])
    else:
        raise ValueError(role)
    return a
