"""Exact unfoldings for tape constrained to a rectangular pier's five exposed faces."""

from dataclasses import dataclass
from fractions import Fraction as Q
import json
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).parent
LAYOUT = json.loads((ROOT / "layout.json").read_text())
Vector = tuple[Q, ...]
Polygons = dict[str, tuple[Vector, ...]]
PATCHES = LAYOUT["patches"]


def rational(value: int | float | str) -> Q:
    return Q(str(value))


def add(a: Vector, b: Vector) -> Vector:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def minus(a: Vector, b: Vector) -> Vector:
    return tuple(x - y for x, y in zip(a, b, strict=True))


def scale(a: Vector, m: Q) -> Vector:
    return tuple(x * m for x in a)


def dot(a: Vector, b: Vector) -> Q:
    return sum((x * y for x, y in zip(a, b, strict=True)), Q(0))


def cross(a: Vector, b: Vector) -> Q:
    return a[0] * b[1] - a[1] * b[0]


def midpoint(points: tuple[Vector, ...]) -> Vector:
    return tuple(sum(col, Q(0)) / len(points) for col in zip(*points, strict=True))


def axis(v: Vector) -> Vector:
    return scale(v, Q(1) / max(abs(x) for x in v))


@dataclass(frozen=True)
class Map:
    origin: Vector
    placed: Vector
    u: Vector
    v: Vector
    image_u: Vector
    image_v: Vector

    def apply(self: "Map", p: Vector) -> Vector:
        rel = minus(p, self.origin)
        return add(
            self.placed,
            add(
                scale(self.image_u, dot(rel, self.u)),
                scale(self.image_v, dot(rel, self.v)),
            ),
        )


def corners(W: Q, D: Q, H: Q) -> Polygons:
    z = Q(0)
    a, b, c, d = (z, z, z), (W, z, z), (W, D, z), (z, D, z)
    A, B, C, E = (z, z, H), (W, z, H), (W, D, H), (z, D, H)
    return {
        "front": (a, b, B, A),
        "back": (d, c, C, E),
        "left": (a, d, E, A),
        "right": (b, c, C, B),
        "crest": (A, B, C, E),
    }


def adjacency(faces: Polygons) -> dict[str, tuple[str, ...]]:
    return {
        k: tuple(t for t in faces if t != k and len(set(faces[k]) & set(faces[t])) == 2)
        for k in faces
    }


def paths(
    net: dict[str, tuple[str, ...]], prefix: tuple[str, ...] = ("front",)
) -> list[tuple[str, ...]]:
    if prefix[-1] == "back":
        return [prefix]
    return [
        route
        for nxt in net[prefix[-1]]
        if nxt not in prefix
        for route in paths(net, (*prefix, nxt))
    ]


def attach(
    surface: Polygons, current: str, following: str, old: Map
) -> tuple[Map, Vector, Vector]:
    a, b = sorted(set(surface[current]) & set(surface[following]))
    u = axis(minus(b, a))
    edge_center = midpoint((a, b))
    direction = minus(midpoint(surface[following]), edge_center)
    v = axis(direction)
    image_a, image_b = old.apply(a), old.apply(b)
    flat_u = axis(minus(image_b, image_a))
    normal = (-flat_u[1], flat_u[0])
    interior = minus(old.apply(midpoint(surface[current])), image_a)
    if dot(normal, interior) > 0:
        normal = scale(normal, Q(-1))
    return Map(a, image_a, u, v, flat_u, normal), image_a, image_b


def seam_cross(start: Vector, end: Vector, a: Vector, b: Vector) -> tuple[Q, Q] | None:
    ray, edge = minus(end, start), minus(b, a)
    determinant = cross(ray, edge)
    if determinant == 0:
        return None
    shift = minus(a, start)
    return cross(shift, edge) / determinant, cross(shift, ray) / determinant


def unfold(
    surface: Polygons, route: tuple[str, ...], blue: Vector, red: Vector
) -> dict[str, object]:
    zero = Q(0)
    chart = Map(
        (zero, zero, zero),
        (zero, zero),
        (Q(1), zero, zero),
        (zero, zero, Q(1)),
        (Q(1), zero),
        (zero, Q(1)),
    )
    gates = []
    for a, b in zip(route, route[1:]):
        chart, p, q = attach(surface, a, b, chart)
        gates.append((p, q))
    start = (blue[0], blue[2])
    end = chart.apply(red)
    candidates = [seam_cross(start, end, *seam) for seam in gates]
    previous = zero
    exists = True
    for hit in candidates:
        if hit is None or not previous < hit[0] < 1 or not 0 < hit[1] < 1:
            exists = False
            break
        previous = hit[0]
    ray = minus(end, start)
    return {
        "route": route,
        "length_sq": dot(ray, ray),
        "valid": exists,
        "start": start,
        "end": end,
        "seams": candidates,
    }


def inside_patch(p: Vector, q: Vector, box: list[float]) -> bool:
    x, X, y, Y = map(rational, box)
    t0, t1 = Q(0), Q(1)
    for a, b, lo, hi in zip(p, q, (x, y), (X, Y), strict=True):
        if a == b:
            if not lo < a < hi:
                return False
            continue
        s, t = sorted(((lo - a) / (b - a), (hi - a) / (b - a)))
        t0 = max(t0, s)
        t1 = min(t1, t)
    return t0 < t1


def compute(control: dict[str, object]) -> dict[str, object]:
    raw = LAYOUT | control
    W, D, H = map(rational, [raw["width"], raw["depth"], raw["height"]])
    p = (rational(raw["blue"][0]), Q(0), rational(raw["blue"][1]))
    q = (rational(raw["red"][0]), D, rational(raw["red"][1]))
    box = corners(W, D, H)
    designs = [unfold(box, route, p, q) for route in paths(adjacency(box))]
    valid = sorted((v for v in designs if v["valid"]), key=lambda v: v["length_sq"])
    if len(valid) < 2 or valid[0]["length_sq"] == valid[1]["length_sq"]:
        raise ValueError(
            "This candidate needs a unique route and a competing valid development."
        )
    winner, runner = valid[:2]
    end = add(
        winner["start"],
        scale(minus(winner["end"], winner["start"]), winner["seams"][0][0]),
    )
    labels = dict(PATCHES)
    if "swap_labels" in raw:
        a, b = raw["swap_labels"]
        labels[a], labels[b] = labels[b], labels[a]
    if "replace_patch" in raw:
        letter, placement = raw["replace_patch"]
        labels[letter] = placement
    answer = "".join(k for k in labels if inside_patch(winner["start"], end, labels[k]))
    if not answer:
        raise ValueError(
            "The multiple-select premise requires at least one correct choice."
        )
    return {
        "answer": answer,
        "winner": winner,
        "runner_up": runner,
        "front_exit": end,
        "developments": designs,
        "route_gap": sqrt(runner["length_sq"]) - sqrt(winner["length_sq"]),
        "patches": labels,
    }


def audit() -> None:
    receipt = {
        "base": compute({}),
        "omissions": {k: compute(v) for k, v in LAYOUT["omissions"].items()},
    }
    (ROOT / "metrics.json").write_text(
        json.dumps(receipt, indent=2, default=str) + "\n"
    )
    for key, data in [("base", receipt["base"]), *receipt["omissions"].items()]:
        print(
            key,
            data["answer"],
            data["winner"]["route"],
            data["runner_up"]["route"],
            round(data["route_gap"], 4),
            data["front_exit"],
        )
        if key == "base":
            print(
                [
                    (x["route"], str(x["length_sq"]), x["valid"])
                    for x in data["developments"]
                ]
            )


if __name__ == "__main__":
    audit()
