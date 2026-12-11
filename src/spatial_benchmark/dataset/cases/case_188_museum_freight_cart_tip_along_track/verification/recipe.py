"""Read actual switch, signed rail profile, wheelbase and loaded center coordinates."""

from itertools import product
from math import floor, ceil
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe
from ..layout import FIELDS, OPTIONS, QUERY

PREFIX = "freight_pitch"
PIXELS = 2.0


def place(
    photo: Record, name: str, origin: str, start: str, end: str, axis: int
) -> tuple[float, float]:
    p, a, b, c = (point(photo, key)[axis] for key in (name, origin, start, end))
    return signed_interval(p, a, a + c - b, 1000, PIXELS * 1.5)


def spread(v: list[float]) -> list[int]:
    return [floor(min(v)), ceil(max(v))]


def read(root: Path, geom: Record, world: Record) -> Record:
    rows = {}
    for variant, shots in observations(root, geom, world, 4).items():
        switch, tracked, chassis, loads = (shots[k] for k in ("1", "2", "4", "5"))
        switch_y = point(switch, "switch")[1]
        candidates = sorted(
            (abs(switch_y - point(switch, k)[1]), i)
            for i, k in enumerate(("socketblue", "socketamber"))
        )
        if candidates[1][0] - candidates[0][0] < 15:
            raise ValueError(
                "Fitted guide tongue does not resolve a single rail profile."
            )
        lane = candidates[0][1]
        points = [point(tracked, f"route{lane}-{i}") for i in range(3)]
        runs = []
        slopes = []
        for i in (0, 1):
            x, z = points[i]
            u, v = points[i + 1]
            runs.append(
                place(
                    tracked,
                    f"route{lane}-{i + 1}",
                    f"route{lane}-{i}",
                    "trackZero",
                    "trackX",
                    0,
                )
            )
            g = [
                1000 * (z - v + a) / (u - x + b)
                for a, b in product((-2 * PIXELS, 2 * PIXELS), repeat=2)
            ]
            slopes.append((min(g), max(g)))
        span = place(chassis, "axle1", "axle0", "body0", "body1", 0)
        if min(r[0] for r in runs) <= span[1]:
            raise ValueError(
                "Each true grade must contain the full wheel contact span."
            )
        terms = {
            "half": spread([u * 500 for u in span]),
            "upRun": spread([1000 * u for u in runs[0]]),
            "downRun": spread([1000 * u for u in runs[1]]),
        }
        for k in OPTIONS:
            coords = []
            for axis, refs in enumerate((("x0", "x1"), ("z0", "z1"))):
                bands = [
                    place(loads, k + edge, k + "base", k + refs[0], k + refs[1], axis)
                    for edge in ("left", "right")
                ]
                coords.append(tuple((a + b) / 2 for a, b in zip(*bands, strict=True)))
            for label, slope in zip(("lo", "hi"), slopes, strict=True):
                terms[label + k] = spread(
                    [1000 * x - z * g for x, z, g in product(*coords, slope)]
                )
        rows[variant] = {
            "bounds": terms,
            "photos": shots,
            "branch": lane,
            "slope_permille": [list(k) for k in slopes],
            "longest_horizontal_wheelbase_mm": span[1],
            "read_tolerance_px": PIXELS,
        }
    return rows


def proofs(geom: Record, answers: dict[str, str], source: Record) -> list[str]:
    output = ["open FreightCart"]
    for variant, key in answers.items():
        stem = f"{PREFIX}_{variant}"
        output.extend(
            option_certificates(
                stem,
                FIELDS,
                geom["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                key,
            )
        )
        admits = stem + "_admits"
        output.append(
            theorem(
                stem + "_extrema_attainable",
                f"∀ s, {admits} s → 2 * s.half < s.upRun ∧ 2 * s.half < s.downRun",
                f"by\n  intro s observed\n  simp [ {admits} ] at observed\n  omega",
            )
        )
    output.append("#print axioms FreightCart.secantBounds")
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    multiple_select=True,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
