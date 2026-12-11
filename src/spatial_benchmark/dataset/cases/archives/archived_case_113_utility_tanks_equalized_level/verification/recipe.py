"""Read planar areas, observed levels and an independently visible installed hose."""

from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, OPTIONS, QUERY, TANKS

PREFIX = "utility_equalization"
Band = tuple[float, float]


def signed(p: float, o: float, length: float) -> Band:
    return signed_interval(p, o, o + length, 1000, 2.8)


def read(root: Path, geom: Record, world: Record) -> Record:
    rows = {}
    for variant, shots in observations(root, geom, world, 3).items():
        upper, lower, back = (shots[k] for k in ("1", "2", "4"))
        ordered = list(TANKS)
        receiving = point(back, "joint")[0]
        candidates = sorted(
            (abs(receiving - point(back, "rear" + name.title())[0]), i)
            for i, name in enumerate(ordered)
            if i
        )
        if candidates[1][0] - candidates[0][0] < 24:
            raise ValueError(
                "Both hose endpoints cannot be bound to the same physical pair."
            )
        index = candidates[0][1]
        lx = point(upper, "groundX")[0] - point(upper, "ground0")[0]
        ly = point(upper, "groundY")[1] - point(upper, "ground0")[1]
        lo, hi = point(lower, "zero")[1], point(lower, "pitch")[1]
        area = {}
        heights = {}
        area_pixels = {}
        height_pixels = {}
        uncertainty = 2.0
        for name in (ordered[0], ordered[index]):
            x0, y0 = point(upper, name + "p")
            x, y = point(upper, name + "x")[0], point(upper, name + "y")[1]
            w = signed(x, x0, lx)
            d = signed(y, y0, ly)
            value = [a * b for a, b in product(w, d)]
            area[name] = (min(value), max(value))
            z = point(lower, name + "level")[1]
            heights[name] = signed(z, lo, hi - lo)
            dx, dy = abs(x - x0), abs(y - y0)
            margin = 2 * uncertainty
            if min(dx, dy) <= margin:
                raise ValueError("Unresolved rectangular footprint.")
            area_pixels[name] = (
                (dx - margin) * (dy - margin),
                (dx + margin) * (dy + margin),
            )
            height_pixels[name] = (z - uncertainty, z + uncertainty)
        a, b = ordered[0], ordered[index]
        # In a single view the area-pitch factors cancel in the weighted
        # mean. Linear vertical image coordinates have the same affine
        # transform for the two waterlines and every gauge edge.
        samples = [
            (m * h + n * k) / (m + n)
            for m, n, h, k in product(
                area_pixels[a], area_pixels[b], height_pixels[a], height_pixels[b]
            )
        ]
        pixels = (min(samples), max(samples))
        estimates = [value for px in pixels for value in signed(px, lo, hi - lo)]
        fields = {
            "received": [index, index],
            "level": [floor(min(estimates)), ceil(max(estimates))],
        }
        scale = (abs(hi - lo) - 2 * uncertainty, abs(hi - lo) + 2 * uncertainty)
        for k in OPTIONS:
            edge_lo = point(lower, k + "lo")[1]
            edge_hi = point(lower, k + "hi")[1]
            above = (
                edge_lo - uncertainty - pixels[1],
                edge_lo + uncertainty - pixels[0],
            )
            below = (
                pixels[0] - edge_hi - uncertainty,
                pixels[1] - edge_hi + uncertainty,
            )
            for key, coverage in (("above" + k, above), ("below" + k, below)):
                mm = [1000 * m / s for m, s in product(coverage, scale)]
                fields[key] = [floor(min(mm)), ceil(max(mm))]
        rows[variant] = {
            "bounds": fields,
            "original_cues": shots,
            "connected_pair": [a, b],
            "areas_mm2": {name: list(span) for name, span in area.items()},
            "levels_mm": {name: list(span) for name, span in heights.items()},
        }
    return rows


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    result = ["open UtilityTank"]
    for variant, key in answers.items():
        result.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {k: tuple(span) for k, span in evidence[variant]["bounds"].items()},
                key,
            )
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
