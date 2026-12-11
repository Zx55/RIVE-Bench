"""Exact direct-link geometry for horizontal and vertical rectangular hoop pairs."""

from collections.abc import Iterator
from copy import deepcopy
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
Point = tuple[Fraction, Fraction, Fraction]
Interval = tuple[Fraction, Fraction]
Record = dict[str, Any]


def read() -> Record:
    return json.loads((ROOT / "layout.json").read_text(), parse_float=Fraction)


def points_in_order(u: Interval, v: Interval) -> Iterator[tuple[Fraction, Fraction]]:
    yield from ((u[0], v[0]), (u[0], v[1]), (u[1], v[1]), (u[1], v[0]))


def brass_segments(hoop: Record) -> list[tuple[Point, Point]]:
    points = [(x, y, hoop["z"]) for x, y in points_in_order(hoop["x"], hoop["y"])]
    return list(zip(points, points[1:] + points[:1], strict=True))


def upright_segments(hoop: Record) -> list[tuple[Point, Point]]:
    points = [
        (s, hoop["offset"], z) if hoop["axis"] == "x" else (hoop["offset"], s, z)
        for s, z in points_in_order(hoop["span"], hoop["z"])
    ]
    return list(zip(points, points[1:] + points[:1], strict=True))


def strict_inside(value: Fraction, span: Interval) -> bool:
    return span[0] < value < span[1]


def crossing_data(base: Record, upright: Record, projected: bool = False) -> Record:
    along = upright["axis"]
    across = "y" if along == "x" else "x"
    in_height = strict_inside(base["z"], upright["z"])
    in_strip = strict_inside(upright["offset"], base[across])
    inside = [strict_inside(v, base[along]) for v in upright["span"]]
    count = sum(inside) * int(in_strip and (in_height or projected))
    return {
        "z_straddles": in_height,
        "plane_cuts_disk": in_strip,
        "upright_endpoints_within_disk_span": inside,
        "disk_crossings": count,
        "interlocked": count == 1,
        "height_margin": min(abs(base["z"] - level) for level in upright["z"]),
        "transverse_margin": min(
            abs(upright["offset"] - bound) for bound in base[across]
        ),
        "endpoint_margins": [
            min(abs(value - edge) for edge in base[along]) for value in upright["span"]
        ],
    }


def summarize(config: Record) -> Record:
    selected = config["brass"][config["tagged"]]
    facts = {h["tag"]: crossing_data(selected, h) for h in config["hoops"].values()}
    projections = {
        h["tag"]: crossing_data(selected, h, projected=True)
        for h in config["hoops"].values()
    }
    return {
        "tagged_hoop": config["tagged"],
        "per_option": facts,
        "answer": "".join(sorted(k for k, v in facts.items() if v["interlocked"])),
        "projection_only": "".join(
            sorted(k for k, v in projections.items() if v["interlocked"])
        ),
        "any_piercing": "".join(
            sorted(k for k, v in facts.items() if v["disk_crossings"])
        ),
    }


def alternative(config: Record, key: int) -> Record:
    alt = deepcopy(config)
    if key == 1:
        alt["brass"]["lower"]["y"][1] = Fraction(22, 10)
    elif key == 2:
        alt["hoops"]["coral"]["z"][0] = -1
    elif key == 3:
        alt["hoops"]["gray_x"]["tag"], alt["hoops"]["gray_y"]["tag"] = (
            alt["hoops"]["gray_y"]["tag"],
            alt["hoops"]["gray_x"]["tag"],
        )
    elif key == 4:
        alt["tagged"] = "upper"
    else:
        raise ValueError(key)
    return alt


def distance_sq_between(s: tuple[Point, Point], t: tuple[Point, Point]) -> Fraction:
    """Distance between two orthogonal-to-grid axis-aligned centerline segments."""
    a = [sorted(row) for row in zip(*s, strict=True)]
    b = [sorted(row) for row in zip(*t, strict=True)]
    return sum(max(p[0] - q[1], q[0] - p[1], 0) ** 2 for p, q in zip(a, b, strict=True))


def physical_checks(config: Record) -> Record:
    lines = {
        **{key: brass_segments(spec) for key, spec in config["brass"].items()},
        **{key: upright_segments(spec) for key, spec in config["hoops"].items()},
    }
    distances = {
        f"{a}/{b}": min(
            distance_sq_between(s, t) for s, t in product(lines[a], lines[b])
        )
        for a, b in combinations(lines, 2)
    }
    assert min(distances.values()) > (2 * Fraction(config["wire_radius"])) ** 2
    return {
        "all_hoops_disjoint": True,
        "minimum_squared_centerline_distance": min(distances.values()),
        "pairwise_squared_centerline_distances": distances,
    }


def certificates() -> Record:
    reading = read()
    cases = {"base": reading} | {
        f"omit_{v}": alternative(reading, v) for v in range(1, 5)
    }
    return {
        key: summarize(config) | physical_checks(config)
        for key, config in cases.items()
    }


if __name__ == "__main__":
    (ROOT / "private-certificates.json").write_text(
        json.dumps(certificates(), default=str, indent=2) + "\n"
    )
