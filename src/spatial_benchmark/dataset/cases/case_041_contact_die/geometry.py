"""Private integer geometry for a fixed noncommuting cube transport."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
from typing import Any
import json

Record = dict[str, Any]
Vec = tuple[int, int, int]
Point = tuple[int, int]
Mat = tuple[Vec, Vec, Vec]
ROOT = Path(__file__).resolve().parent
IDENTITY: Mat = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
ROLES: dict[str, tuple[int, int]] = {"E": (1, 0), "N": (0, 1)}
TURN: dict[str, Mat] = {
    "E": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
    "N": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
}


def read() -> Record:
    return json.loads((ROOT / "layout.json").read_text())


def dot(a: Vec, b: Vec) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def transpose(matrix: Mat) -> Mat:
    a, b, c = matrix
    return ((a[0], b[0], c[0]), (a[1], b[1], c[1]), (a[2], b[2], c[2]))


def rotate(frame: Mat, point: Vec) -> Vec:
    return (dot(frame[0], point), dot(frame[1], point), dot(frame[2], point))


def compose(a: Mat, b: Mat) -> Mat:
    bt = transpose(b)
    return tuple(rotate(bt, row) for row in a)


def frame(word: str) -> Mat:
    pose = IDENTITY
    for step in word:
        pose = compose(TURN[step], pose)
    return pose


def vertices(word: str) -> list[Point]:
    route = [(0, 0)]
    for step in word:
        x, y = route[-1]
        dx, dy = ROLES[step]
        route.append((x + dx, y + dy))
    return route


def track(routes: list[str]) -> tuple[set[Point], set[frozenset[Point]]]:
    visited = set()
    edges = set()
    for word in routes:
        cells = vertices(word)
        visited.update(cells)
        edges.update(frozenset((a, b)) for a, b in zip(cells, cells[1:]))
    return visited, edges


def read_path(routes: list[str], selector: int) -> str:
    """Recover the unique open directed path from physical wall/bridge adjacency."""
    _, edges = track(routes)
    start, finish = (0, 0), (3, 3)
    block = vertices(routes[1 - selector])[1]
    edges.remove(frozenset((start, block)))
    choices: dict[Point, list[tuple[Point, str]]] = defaultdict(list)
    for edge in edges:
        a, b = sorted(edge)
        delta = b[0] - a[0], b[1] - a[1]
        move = next(key for key, dv in ROLES.items() if dv == delta)
        choices[a].append((b, move))
    cell = start
    path = []
    while cell != finish:
        assert len(choices[cell]) == 1
        cell, step = choices[cell][0]
        path.append(step)
    return "".join(path)


def world_for(config: Record, omit: str | None) -> Record:
    if omit is None:
        return config
    variant = deepcopy(config)
    for key, value in config["omissions"][omit].items():
        if key == "copper_move":
            before, after = value
            variant["copper"].remove(before)
            variant["copper"].append(after)
        elif key == "probe":
            probe, site = value
            variant["probes"][probe] = site
        else:
            variant[key] = value
    return variant


def fitted_probes(config: Record) -> dict[str, Vec]:
    """The east comb can half-turn about the normal to its own mounting face."""
    result = {}
    for label, (x, y, z) in config["probes"].items():
        turned = config["probe_turn"] and label in "CD"
        result[label] = (x, -y, -z) if turned else (x, y, z)
    return result


def result(config: Record, pose: Mat | None = None) -> Record:
    seq = read_path(config["routes"], config["active_route"])
    pose = frame(seq) if pose is None else pose
    inverse = transpose(pose)
    pads = {tuple(p) for p in config["copper"]}
    mapped = {
        label: rotate(inverse, tuple(p)) for label, p in fitted_probes(config).items()
    }
    r = Q(str(config["pad_radius"])) + Q(str(config["probe_radius"]))
    result = {}
    for name, p in mapped.items():
        (fixed,) = (i for i, x in enumerate(p) if abs(x) == config["die_half_width"])
        # A pad on an adjacent face cannot overlap any in-face probe near these
        # guarded sites. Considering both surfaces means testing exact face first.
        candidates = [q for q in pads if q[fixed] == p[fixed]]
        d2 = min(
            (sum((a - b) ** 2 for a, b in zip(p, q, strict=True)) for q in candidates),
            default=99,
        )
        result[name] = {
            "body_point": p,
            "nearest_pad_sq_distance": d2,
            "contact": d2 <= r * r,
        }
    return {
        "route": seq,
        "body_frame": pose,
        "top_body": rotate(inverse, (0, 0, 1)),
        "east_body": rotate(inverse, (1, 0, 0)),
        "answer": "".join(s for s, verdict in result.items() if verdict["contact"]),
        "probes": result,
    }
