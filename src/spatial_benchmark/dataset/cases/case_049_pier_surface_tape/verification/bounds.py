"""Exact interval certificates for measured tape routes and inlay edges."""

from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor, sqrt
from typing import Self

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.geometry import (
    compute,
    minus,
)
from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.layout import (
    LAYOUT,
    OPTIONS,
    alteration,
)

SCALE = 1000
DEN = 1024
TOLERANCE = (0.035, 0.056, 0.035, 0.025, 0.025, 0.044, 0.027)
EDGE_PAD = 0.019


@dataclass(frozen=True)
class Band:
    lo: int
    hi: int

    def __add__(self: Self, b: Self) -> Self:
        return Band(self.lo + b.lo, self.hi + b.hi)

    def __sub__(self: Self, b: Self) -> Self:
        return Band(self.lo - b.hi, self.hi - b.lo)

    def __mul__(self: Self, b: int | Self) -> Self:
        values = [
            x * y
            for x in self.pair()
            for y in (b.pair() if isinstance(b, Band) else (b,))
        ]
        return Band(min(values), max(values))

    def pair(self: Self) -> list[int]:
        return [self.lo, self.hi]


Geometry = list[Band]
Tiles = dict[str, list[Band]]


def exact(state: str) -> tuple[list[int], dict[str, list[int]]]:
    world = LAYOUT | alteration(state)
    coords = [
        world["width"],
        world["depth"],
        world["height"],
        *world["blue"],
        *world["red"],
    ]
    shapes = compute(alteration(state))["patches"]

    def scaled(values: list[float]) -> list[int]:
        return [int(Fraction(str(x)) * SCALE) for x in values]

    return scaled(coords), {letter: scaled(shapes[letter]) for letter in OPTIONS}


def measured(reading: Record) -> tuple[Geometry, Tiles]:
    def outward(v: float, pad: float) -> Band:
        return Band(floor((v - pad) * SCALE), ceil((v + pad) * SCALE))

    geom = [
        outward(x, pad) for x, pad in zip(reading["geometry"], TOLERANCE, strict=True)
    ]
    tiles = {
        k: [outward(x, EDGE_PAD) for x in reading["inlays"][k]["bounds"]]
        for k in OPTIONS
    }
    return geom, tiles


def lengths(g: Geometry) -> tuple[list[tuple[Band, Band]], list[Band]]:
    w, d, h, x, z, X, Z = g
    xz = [
        (d * -1 - x - X, Z - z),
        (d * -1 - h - x + Z, h - z + X),
        (w * -1 - d - x + X, w + h * 2 - z - Z),
        (w * 2 + d - x - X, Z - z),
        (w + d + h - x - Z, w + h - z - X),
        (w + d - x + X, w + h * 2 - z - Z),
        (X - x, d + h * 2 - z - Z),
        (h * -1 - x + Z, d + h - z + X),
        (w + h - x - Z, w + d + h - z - X),
    ]
    return xz, [vx * vx + vz * vz for vx, vz in xz]


def certificate(state: str, geom: Geometry, tiles: Tiles) -> Record:
    ideal = compute(alteration(state))
    candidates = ideal["developments"]
    route = next(
        i for i, r in enumerate(candidates) if r["route"] == ideal["winner"]["route"]
    )
    rays, rank = lengths(geom)
    displaced = lengths([Band(x, x) for x in exact(state)[0]])[0]
    for development, (dx, dz) in zip(candidates, displaced, strict=True):
        if [dx.lo, dz.lo] != [
            v * SCALE for v in minus(development["end"], development["start"])
        ]:
            raise ValueError(
                "Independent 3D unfolding disagrees with a Lean linear form."
            )

    competitors = min(score.lo for i, score in enumerate(rank) if i != route)
    if route not in (0, 3, 6) or rank[route].hi >= competitors:
        raise ValueError(
            f"Measured route intervals fail to rank strictly in {state}: {rank}."
        )

    dx, dz = rays[route]
    x, z = geom[3:5]
    answers = {}
    for key, (left, right, bottom, top) in tiles.items():
        if key in ideal["answer"]:
            candidates = []
            for n in range(1, DEN):
                px, pz = x * DEN + dx * n, z * DEN + dz * n
                clearance = min(
                    px.lo - left.hi * DEN,
                    right.lo * DEN - px.hi,
                    pz.lo - bottom.hi * DEN,
                    top.lo * DEN - pz.hi,
                )
                candidates.append((clearance, n))
            gap, num = max(candidates)
            if gap <= 0:
                raise ValueError(
                    f"{state}/{key} lacks a robust interior witness: {gap / DEN / SCALE}."
                )
            answers[key] = {
                "crosses": True,
                "t": [num, DEN],
                "clearance_local": gap / DEN / SCALE,
            }
        else:
            sides = dx * (Band(bottom.lo, top.hi) - z) - dz * (
                Band(left.lo, right.hi) - x
            )
            if sides.lo <= 0 <= sides.hi:
                raise ValueError(
                    f"{state}/{key} lacks a robust signed separating band: {sides}."
                )
            answers[key] = {"crosses": False, "signed_separation": sides.pair()}

    return {
        "answer": ideal["answer"],
        "winner": route,
        "route": list(ideal["winner"]["route"]),
        "length_squared": [band.pair() for band in rank],
        "length_gap_m": (sqrt(competitors) - sqrt(rank[route].hi)) * 0.15 / SCALE,
        "geometry_bands": [b.pair() for b in geom],
        "tile_bands": {k: [b.pair() for b in v] for k, v in tiles.items()},
        "options": answers,
    }


def exact_certificate(state: str) -> Record:
    geom, tiles = exact(state)
    return certificate(
        state,
        [Band(x, x) for x in geom],
        {k: [Band(x, x) for x in v] for k, v in tiles.items()},
    )
