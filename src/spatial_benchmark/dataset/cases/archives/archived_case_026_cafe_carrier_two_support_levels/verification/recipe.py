"""The hidden support layer feeds every vertical answer verdict."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.lean.terms import integer, theorem

from ..layout import CASE_ID, CONTROLS, FIELDS, LETTERS, MARGINS, margin
from .measure import source


def metric_claim(name: str, world: dict[str, int], answer: str) -> str:
    terms = ", ".join(integer(world[k]) for k in FIELDS)
    truth = ", ".join(str(int(k in answer)) for k in LETTERS)
    return theorem(name, f"metricVerdicts [{terms}] = [{truth}]")


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    statements = ["open Survey"]
    for variant, answer in answers.items():
        name = f"{CASE_ID}_{variant}"
        world = geometry["worlds"][variant]["witness"]
        statements.append(metric_claim(name + "_both_support_levels", world, answer))
        statements.extend(
            option_certificates(
                name,
                MARGINS,
                {f"guard_{c.lower()}": margin(world, c) for c in LETTERS},
                evidence[variant]["margin_bounds_mm"],
                answer,
            )
        )
    for control, (world, key) in CONTROLS.items():
        statements.append(metric_claim(f"{CASE_ID}_control_{control}", world, key))
    return statements


RECIPE = replace(
    create_recipe(
        prefix=CASE_ID,
        query=CASE_ID,
        read_count=3,
        lean=Path(__file__).parents[1] / "lean",
        multiple=False,
        controls=CONTROLS,
    ),
    source=source,
    proofs=proofs,
)
