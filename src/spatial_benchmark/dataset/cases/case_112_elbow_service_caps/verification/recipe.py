"""Independent RGB reads and per-option source predicates."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_112_elbow_service_caps.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)
from spatial_benchmark.verification.lean.terms import theorem

_ROOM_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=False,
    controls=CONTROLS,
)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    observed = f"{CASE_ID}_base_observed"
    return [
        *_ROOM_RECIPE.proofs(geometry, answers, evidence),
        theorem(
            f"{CASE_ID}_base_near_only_shortcut",
            f"nearVerdicts {observed} = [0, 0, 1, 1]"
            f" ∧ nearVerdicts {observed} ≠ verdicts {observed}",
        ),
        theorem(
            f"{CASE_ID}_base_far_only_shortcut",
            f"farVerdicts {observed} = [0, 1, 1, 0]"
            f" ∧ farVerdicts {observed} ≠ verdicts {observed}",
        ),
    ]


RECIPE = replace(_ROOM_RECIPE, proofs=proofs)
