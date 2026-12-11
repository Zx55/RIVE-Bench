"""Interval certificates for the four signed support margins."""

from fractions import Fraction as Q
from itertools import product
from math import ceil, floor, hypot

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.geometry import (
    Band,
    ORDER,
    band,
    layout,
)

SCALE = 10000
PLAN = 0.023
THICKNESS = 0.032
DEPTH = 0.036
BALL = 0.028
FIELDS = ("outer", "jade", "inset", "amber")


def coords(w: Record) -> Record:
    width, height, thickness = w["body"]
    return {
        "outer": [0, width, 0, height, thickness],
        "jade": [*w["jade_outer"], w["depth_jade"]],
        "inset": [*w["jade_inset"], w["depth_jade"]],
        "amber": [*w["amber_pocket"], w["depth_amber"]],
    }


def exact(state: str) -> Record:
    world = layout(state)

    def measure(value: float) -> int:
        n = Q(str(value)) * SCALE
        if n.denominator != 1:
            raise ValueError("Authored point precision exceeds the exact integer grid.")
        return n.numerator

    return {
        **{key: [measure(x) for x in rs] for key, rs in coords(world).items()},
        "plumb": measure(world["mount_plumb"]),
        "stands": {
            k: [[measure(x) for x in pt] for pt in world["supports"][k]] for k in ORDER
        },
    }


def measured(read: Record, state: str) -> Record:
    def pad(x: float, unf: float) -> list[int]:
        u, r = Q(str(x)) * SCALE, Q(str(unf)) * SCALE
        return [floor(u - r), ceil(u + r)]

    current = coords(read)
    d = {
        k: [
            pad(v, THICKNESS if k == "outer" else DEPTH)
            if i == 4
            else [0, 0]
            if k == "outer" and i in (0, 2)
            else pad(v, PLAN)
            for i, v in enumerate(vals)
        ]
        for k, vals in current.items()
    }

    # Start each observed cyclic order at the measured ball corresponding to
    # the audited chart order. No shape dimensions enter the source bounds.
    phys = exact(state)
    measured_stands = {}
    for key, frame in read["stands"].items():
        obs = frame["centers"]
        observed_order = sorted(
            range(3),
            key=lambda i: sum(
                (v - w / SCALE) ** 2
                for v, w in zip(obs[i], phys["stands"][key][0], strict=True)
            ),
        )
        idx = observed_order[0]
        measured_stands[key] = [
            [pad(x, BALL) for x in pair] for pair in obs[idx:] + obs[:idx]
        ]
    lo, hi = read["saddle"]["plumb_ratio_bounds"]
    return d | {
        "stands": measured_stands,
        "plumb": [floor(lo * SCALE), ceil(hi * SCALE)],
    }


def to_band(values: list[int]) -> Band:
    return Band(Q(values[0]), Q(values[1]))


def axes(p: list[Band]) -> tuple[Band, Band]:
    x, X, y, Y, _ = p
    return X - x, Y - y


def volume(p: list[Band]) -> Band:
    x, y = axes(p)
    return x * y * p[4]


def normal_dot(
    p: list[Band],
    plumb: Band,
    z_pair: Band,
    nx: int,
    ny: int,
    c: int,
) -> Band:
    face = (p[0] + p[1]) * band(nx) + (p[2] + p[3]) * band(ny) - band(c)
    shear = plumb * z_pair * band(nx)
    return volume(p) * (face * band(SCALE) - shear)


def combination(e: list[Band]) -> list[tuple[int, int]]:
    x, y = e
    return [(int(a), int(b)) for a, b in product((x.lo, x.hi), (y.lo, y.hi))]


def exact_intervals(w: Record) -> Record:
    return {
        **{k: [[n, n] for n in w[k]] for k in FIELDS},
        "plumb": [w["plumb"], w["plumb"]],
        "stands": {k: [[[n, n] for n in p] for p in w["stands"][k]] for k in ORDER},
    }


def evaluate(e: Record) -> Record:
    v0, v1, v2, v3 = [list(map(to_band, e[k])) for k in FIELDS]
    remaining = volume(v0) - (volume(v1) - volume(v2)) - volume(v3)
    if remaining.lo <= 0:
        raise ValueError("The measured remainder does not have positive mass.")
    components = (v0, v1, v2, v3)
    oblique = to_band(e["plumb"])
    h = v0[4]
    heights = (h, *((h * band(2)) - v[4] for v in components[1:]))
    choices = {}
    for key, verts in e["stands"].items():
        corners = [list(map(to_band, p)) for p in verts]
        ux, uy = corners[1][0] - corners[0][0], corners[1][1] - corners[0][1]
        vx, vy = corners[2][0] - corners[0][0], corners[2][1] - corners[0][1]
        if (ux * vy - uy * vx).lo <= 0:
            raise ValueError("The measured support triangle could reverse orientation.")
        edges = []
        for a, b in zip(corners, corners[1:] + corners[:1], strict=True):
            bounds = []
            norms = []
            for u, w in product(combination(a), combination(b)):
                nx, ny = u[1] - w[1], w[0] - u[0]
                offset = 2 * (nx * u[0] + ny * u[1])
                x0, x1, x2, x3 = (
                    normal_dot(k, oblique, z, nx, ny, offset)
                    for k, z in zip(components, heights, strict=True)
                )
                bounds.append(x0 - (x1 - x2) - x3)
                norms.append(hypot(nx, ny))
            low, high = min(v.lo for v in bounds), max(v.hi for v in bounds)
            margin = (
                float(low if low > 0 else -high)
                / (2 * float(remaining.hi) * max(norms))
                * 100
                / (SCALE * SCALE)
            )
            edges.append(
                {"bounds": [int(low), int(high)], "strict_distance_mm": margin}
            )
        wholly_inner = all(row["bounds"][0] > 0 for row in edges)
        some_outer = any(row["bounds"][1] < 0 for row in edges)
        if wholly_inner == some_outer:
            raise ValueError(
                f"Native bands fail to fix the edge sign for {key}: {edges}."
            )
        guard = (
            min(x["strict_distance_mm"] for x in edges)
            if wholly_inner
            else max(x["strict_distance_mm"] for x in edges if x["bounds"][1] < 0)
        )
        choices[key] = {"stable": wholly_inner, "edges": edges, "margin_mm": guard}
    result = "".join(key for key in ORDER if choices[key]["stable"])
    return {
        "answer": result,
        "options": choices,
        "bands": e,
        "remaining_volume_bands": [int(remaining.lo), int(remaining.hi)],
    }
