"""Recover rooftop plane grade from independent plan and elevation readings."""

from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import check_geometry
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, QUERY, readings

PREFIX = "canopy_grade"
PITCH = 1000
TOLERANCE = 2.0
Bound = tuple[float, float]


def delta(shot: Record, first: str, last: str, axis: int) -> Bound:
    a, b = point(shot, first)[axis], point(shot, last)[axis]
    return (b - a - 2 * TOLERANCE, b - a + 2 * TOLERANCE)


def ratio(n: Bound, d: Bound) -> Bound:
    if d[0] * d[1] <= 0:
        raise ValueError("Ambiguous sign for calibration pitch.")
    vals = [a / b for a, b in product(n, d)]
    return min(vals), max(vals)


def sub(a: Bound, b: Bound) -> Bound:
    return (a[0] - b[1], a[1] - b[0])


def scaled(a: Bound, factor: float) -> Bound:
    vals = [p * factor for p in a]
    return min(vals), max(vals)


def read(root: Path, geometry: Record, world: Record) -> Record:
    output = {}
    for variant, images in observations(root, geometry, world, 2).items():
        plan, side = images["1"], images["2"]
        xpix = delta(plan, "origin", "oneX", 0)
        ypix = delta(plan, "origin", "oneY", 1)
        zp = delta(side, "zLow", "zHigh", 1)
        x, y = (
            scaled(ratio(delta(plan, "swplan", "start", axis), pitch), PITCH)
            for axis, pitch in enumerate((xpix, ypix))
        )
        width = scaled(ratio(delta(plan, "swplan", "seplan", 0), xpix), PITCH)
        depth = scaled(ratio(delta(plan, "swplan", "nwplan", 1), ypix), PITCH)
        offsets = {
            key: delta(side, key + "foot", key + "high", 1)
            for key in ("sw", "se", "ne")
        }
        # The same reference pitch scales both ends of each elevation difference.
        z_x = scaled(ratio(sub(offsets["se"], offsets["sw"]), zp), PITCH)
        z_y = scaled(ratio(sub(offsets["ne"], offsets["se"]), zp), PITCH)
        rise_x = scaled(ratio(z_x, width), PITCH)
        rise_y = scaled(ratio(z_y, depth), PITCH)
        bounds = (rise_x, rise_y, x, y, width, depth)
        readouts = list(
            zip(*(readings(*values) for values in product(*bounds)), strict=True)
        )
        output[variant] = {
            "bounds": dict(
                zip(
                    FIELDS,
                    ([floor(min(vals)), ceil(max(vals))] for vals in readouts),
                    strict=True,
                )
            ),
            "plan_and_elevation_units": [list(v) for v in bounds],
            "images": images,
            "pixel_tolerance": TOLERANCE,
        }
    return output


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open Canopy"]
    for variant, key in answers.items():
        result.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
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
