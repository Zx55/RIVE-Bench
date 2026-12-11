"""Check the fixture's grid binding and continuous original-derived aperture margins."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.verification.evidence.optical.bounds import Band, least
from spatial_benchmark.verification.evidence.optical.certificates import (
    finite_verdict_lines,
)

from ..layout import CASE_ID

GRID_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls={},
)
PIXEL_PREFIX = CASE_ID + "_pixels"
UNIT = 1000


def source(root, layout, world):
    data = GRID_RECIPE.source(root, layout, world)
    for record in data.values():
        read = {
            key: Band(*(Fraction(str(x)) / 2 for x in row["grid_interval"]))
            for key, row in record["measurement"].items()
        }
        one, zero = Band.around(1), Band.around(0)
        front, back, object_depth = (
            zero - read["calObject"],
            read["calImage"],
            zero - read["object"],
        )
        plane = one / (one / front + one / back - one / object_depth)
        span = read["stencil"] * plane / object_depth
        by_option = {
            c: least(
                plane - read[c + "0"], read[c + "1"] - plane, read[c + "h"] - span
            ).outward(UNIT)
            for c in "ABCD"
        }
        if any(a <= 0 <= b for a, b in by_option.values()):
            raise ValueError(
                f"The continuous pixel interval does not resolve every candidate: {by_option}"
            )
        record.update(
            {
                "answer": "".join(c for c, t in by_option.items() if t[0] > 0),
                "option_bounds": by_option,
                "focus_plane": plane.values(),
                "stencil_image_width": span.values(),
                "scale": UNIT,
            }
        )
    return data


def proofs(layout, answers, data):
    lines = GRID_RECIPE.proofs(layout, answers, data)
    lines += [
        f"def {PIXEL_PREFIX}_{v}_world : List Int := {CASE_ID}_{v}_world"
        for v in answers
    ]
    return lines + finite_verdict_lines(PIXEL_PREFIX, "margin", answers, data)


RECIPE = replace(GRID_RECIPE, source=source, proofs=proofs)
