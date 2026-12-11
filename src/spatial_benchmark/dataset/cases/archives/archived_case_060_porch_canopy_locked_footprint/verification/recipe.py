"""Certify the exact state and every four-boundary footprint decision."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import integer, theorem

from ..layout import CASE_ID, CONTROLS, FIELDS, MARGINS, clearance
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
        statements.append(metric_claim(name + "_full_footprint", world, answer))
        statements.extend(
            option_certificates(
                name,
                MARGINS,
                {f"guard_{k.lower()}": clearance(world, k) for k in "ABCD"},
                evidence[variant]["margin_bounds_mm"],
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
