"""Verify the observed hoop intersections and each constructive escape witness."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_200_installation_cord_closed_rings.layout import (
    CONTROLS,
    audit,
    decode,
)
from spatial_benchmark.verification.lean.terms import theorem

CASE_ID = "installation_cord_closed_rings"
BASE_RECIPE = scene_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    count=4,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    statements = BASE_RECIPE.proofs(geometry, answers, evidence)
    for variant, label in answers.items():
        prefix = f"{CASE_ID}_{variant}"
        for index, letter in enumerate("ABCD"):
            if letter in label:
                continue
            witness = evidence[variant]["calibration"][letter]["pairwise_separation"]
            predicate = (
                "canSlideLengthwise" if witness["axis"] == "x" else "canSlideLaterally"
            )
            statements.append(
                theorem(
                    f"{prefix}_{letter.lower()}_separates",
                    f"{predicate} {prefix}_world {index}",
                    f"by unfold {predicate}; decide",
                )
            )
    return statements


RECIPE = replace(BASE_RECIPE, proofs=proofs)
