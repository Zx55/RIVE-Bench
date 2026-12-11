"""Read registered same-duration drift and progress from the six originals."""

from itertools import product
from math import floor, ceil
from pathlib import Path
from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.recipe import Recipe
from ..layout import FIELDS, OPTIONS, QUERY

PREFIX = "quay_current"
Band = tuple[float, float]
TOLERANCE = 1.8


def difference(
    first: Record, second: Record, a: str, b: str, ref: str, axis: int
) -> Band:
    origin = point(first, ref + "0")[axis]
    axis_mark = point(first, ref + ("x", "y")[axis])[axis]
    delta = point(second, b)[axis] - point(first, a)[axis]
    pitch = axis_mark - origin
    if abs(pitch) <= 2 * TOLERANCE:
        raise ValueError("The same-photo scale cannot be isolated.")
    changes = [
        1000 * (delta + u) / (pitch + v)
        for u, v in product((-2 * TOLERANCE, 2 * TOLERANCE), repeat=2)
    ]
    return (min(changes), max(changes))


def spread(a: Band) -> list[int]:
    return [floor(a[0]), ceil(a[1])]


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, shots in observations(root, geometry, world, 5).items():
        quay, early, late, start, finish = (shots[k] for k in ("1", "2", "4", "5", "6"))
        for first, second, name in ((early, late, "drift"), (start, finish, "pace")):
            for suffix in ("0", "x", "y"):
                if any(
                    abs(u - v) > 0.75
                    for u, v in zip(
                        point(first, name + suffix),
                        point(second, name + suffix),
                        strict=True,
                    )
                ):
                    raise ValueError("Matched photos change orientation or scale.")
        drift = difference(early, late, "cork", "cork", "drift", 1)
        forward = difference(start, finish, "kayak", "kayak", "pace", 0)
        across = difference(start, finish, "kayak", "kayak", "pace", 1)
        distance = difference(quay, quay, "raft", "nearA", "quay", 0)
        if forward[0] <= 0:
            raise ValueError(
                "The ground track does not provably meet the quay in the forward direction."
            )
        hits = [
            (a + b) * d / v for a, b, d, v in product(drift, across, distance, forward)
        ]
        bounds = {
            "intercept": spread((min(hits), max(hits))),
            "drift": spread(drift),
            "advance": spread(forward),
        }
        if max(abs(pos) for pos in hits) >= 4000:
            raise ValueError(
                "The bounded path could reach a side edge before the quay."
            )
        for k in OPTIONS:
            for side in ("near", "far"):
                name = side + k
                bounds[name] = spread(difference(quay, quay, "raft", name, "quay", 1))
        result[variant] = {
            "bounds": bounds,
            "photos": shots,
            "distance_mm": list(distance),
            "paddle_component_mm": list(across),
            "pixel_tolerance": TOLERANCE,
        }
    return result


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open QuayCurrent"]
    for variant, key in answers.items():
        output.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {
                    name: tuple(span)
                    for name, span in evidence[variant]["bounds"].items()
                },
                key,
            )
        )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
