"""Photograph nominal tub, actual grade and all axle intervals separately."""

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
from ..layout import FIELDS, OPTIONS, QUERY

PREFIX = "ramp_cart"
PX = 2.0
Band = tuple[float, float]


def measure(view: Record, key: str, zero: str, a: str, b: str, axis: int) -> Band:
    def px(name: str) -> float:
        return point(view, name)[axis]

    return signed_interval(px(key), px(zero), px(zero) + (px(b) - px(a)), 1000, 3.0)


def grade(view: Record) -> Band:
    x0, z0 = point(view, "rampL")
    x1, z1 = point(view, "rampR")
    values = [
        1000 * (z0 - z1 + a) / (x1 - x0 + b)
        for a, b in product((-2 * PX, 2 * PX), repeat=2)
    ]
    return min(values), max(values)


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, photos in observations(root, geometry, world, 3).items():
        body, lip, gallery = (photos[k] for k in ("1", "2", "3"))
        left, right = (
            measure(body, key, "zeroX", "xRef", "xPitch", 0)
            for key in ("bodyL", "bodyR")
        )
        low, high = (
            measure(body, key, "zeroZ", "zeroZ", "zPitch", 1)
            for key in ("bodyL", "bodyR")
        )
        center = tuple((a + b) / 2 for a, b in zip(left, right, strict=True))
        height = tuple((a + b) / 2 for a, b in zip(low, high, strict=True))
        slope = grade(lip)
        xs = [1000 * x - z * g for x, z, g in product(center, height, slope)]
        fields = {"projection": [floor(min(xs)), ceil(max(xs))]}
        for k in OPTIONS:
            for side in ("left", "right"):
                begin, end = measure(
                    gallery, k + side[0], k + "fl", k + "fl", k + "fr", 0
                )
                fields[side + k] = [
                    floor(1000 * (begin - 650)),
                    ceil(1000 * (end - 650)),
                ]
        result[variant] = {
            "bounds": fields,
            "photos": photos,
            "grade_permille": list(slope),
            "center_mm": list(center),
            "height_mm": list(height),
        }
    return result


def proofs(geom: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open RampCart"]
    for variant, key in answers.items():
        result.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geom["worlds"][variant]["witness"],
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
