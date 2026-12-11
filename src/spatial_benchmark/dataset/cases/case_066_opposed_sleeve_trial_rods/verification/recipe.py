"""Read registered rods, axial spans, and installed sleeve center from original RGB."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.dataset.cases.case_066_opposed_sleeve_trial_rods.layout import (
    CASE_ID,
    CONTROLS,
)

BASE_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=4,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


def proofs(geometry: Record, labels: dict[str, str], evidence: Record) -> list[str]:
    common = BASE_RECIPE.proofs(geometry, labels, evidence)
    return common + [
        theorem(
            f"{CASE_ID}_{variant}_physical_bracket",
            f"physicalBracket {CASE_ID}_{variant}_world = true",
        )
        for variant in labels
    ]


RECIPE = replace(BASE_RECIPE, proofs=proofs)
