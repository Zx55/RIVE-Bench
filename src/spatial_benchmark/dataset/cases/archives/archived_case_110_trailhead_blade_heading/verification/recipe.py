"""Register the visible arrow and read both actual sides of every gate."""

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
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, OPTIONS, QUERY, XB, YB, readings

PREFIX = "trail_blade"


def place(shot: Record, name: str) -> tuple[tuple[float, float], ...]:
    out = []
    target = point(shot, name)
    for axis, (bounds, label) in enumerate(zip((XB, YB), ("fx", "fy"), strict=True)):
        left, right = bounds
        lo, hi = signed_interval(
            target[axis],
            point(shot, "f0")[axis],
            point(shot, label)[axis],
            right - left,
            2.0,
        )
        out.append((left + lo, left + hi))
    return tuple(out)


def read(root: Path, geometry: Record, world: Record) -> Record:
    answer = {}
    for variant, photos in observations(root, geometry, world, 2).items():
        map_view, arrow_view = (photos[k] for k in ("1", "2"))
        start = place(arrow_view, "origin")
        tip = place(arrow_view, "tip")
        direction = tuple(
            (a[0] - b[1], a[1] - b[0]) for a, b in zip(tip, start, strict=True)
        )
        fields = []
        for k in OPTIONS:
            lo = place(map_view, k + "lo")
            hi = place(map_view, k + "hi")
            bounds = [
                (a[0] - b[1], a[1] - b[0])
                for a, b in zip((*lo, *hi), (*start, *start), strict=True)
            ]
            samples = [
                readings(dx, dy, (x0, y0), (x1, y1))
                for dx, dy, x0, y0, x1, y1 in product(*direction, *bounds)
            ]
            fields.extend(
                [floor(min(c)), ceil(max(c))] for c in zip(*samples, strict=True)
            )
        answer[variant] = {
            "bounds": dict(zip(FIELDS, fields, strict=True)),
            "photographs": photos,
            "arrow_components_mm": [list(band) for band in direction],
            "tolerance_px": 2,
        }
    return answer


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    statements = ["open TrailBlade"]
    for variant, answer in answers.items():
        statements.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                answer,
            )
        )
    return statements


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
