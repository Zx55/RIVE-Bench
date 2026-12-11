"""Read actual lip centers and stopper correspondence from two original views."""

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

from ..layout import FIELDS, OPTIONS, QUERY

PREFIX = "greenhouse_lip"


def source(root: Path, geometry: Record, world: Record) -> Record:
    rows = {}
    for variant, photos in observations(root, geometry, world, 2).items():
        elevations, fittings = (photos[k] for k in ("1", "3"))
        a = point(elevations, "zero")[1]
        b = point(elevations, "metric")[1]
        values = {}
        closure = point(fittings, "blind")[0]
        dx = {k: abs(point(fittings, "tray" + k)[0] - closure) for k in OPTIONS}
        order = sorted(dx, key=dx.get)
        if dx[order[1]] - dx[order[0]] < 15:
            raise ValueError("The cap cannot be independently matched to one tray.")
        for k in OPTIONS:
            low, high = signed_interval(
                point(elevations, "lip" + k)[1], a, b, 1000, 2.0
            )
            values["lip" + k] = [floor(low), ceil(high)]
            values["open" + k] = [int(k != order[0])] * 2
        rows[variant] = {
            "bounds": values,
            "closed": order[0],
            "cap_x_alignment_px": dx,
            "photos": photos,
            "read_tolerance_px": 2.0,
        }
    return rows


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    parts = ["open GreenhouseLip"]
    for variant, key in answers.items():
        parts.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                key,
            )
        )
    return parts


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
