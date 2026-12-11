"""Certify the exact fit and each source-only two-face verdict."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_042_upright_loaded_case_openings.case import (
    CASE_ID,
)
from spatial_benchmark.dataset.cases.archives.archived_case_042_upright_loaded_case_openings.layout import (
    CONTROLS,
    FIELDS,
    MARGINS,
    margins,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import integer, theorem

from .measure import source


def metric_claim(name: str, world: dict[str, int], answer: str) -> str:
    parts = ", ".join(integer(world[key]) for key in FIELDS)
    truth = ", ".join(str(int(k in answer)) for k in "ABCD")
    return theorem(name, f"metricVerdicts [{parts}] = [{truth}]")


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    statements = ["open Survey"]
    for variant, answer in answers.items():
        name = f"{CASE_ID}_{variant}"
        world = geometry["worlds"][variant]["witness"]
        statements.append(metric_claim(name + "_world_faces", world, answer))
        statements.extend(
            option_certificates(
                name,
                MARGINS,
                margins(world),
                evidence[variant]["clearance_bounds_mm"],
                answer,
            )
        )
    for control, (world, answer) in CONTROLS.items():
        statements.append(metric_claim(f"{CASE_ID}_control_{control}", world, answer))
    return statements


RECIPE = replace(
    create_recipe(
        prefix=CASE_ID,
        query=CASE_ID,
        read_count=2,
        lean=Path(__file__).parents[1] / "lean",
        multiple=False,
        controls=CONTROLS,
    ),
    source=source,
    proofs=proofs,
)
