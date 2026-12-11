"""Evidence extraction, Lean instances, and photographed-source checks."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.terms import theorem

from ..layout import CASE_ID, CONTROLS, QUERY

_ROOM_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    return _ROOM_RECIPE.proofs(geometry, answers, evidence) + [
        theorem(
            f"{CASE_ID}_{variant}_endpoint_shortcut",
            f"endpointVerdicts {CASE_ID}_{variant}_observed = {verdicts}"
            f" ∧ endpointVerdicts {CASE_ID}_{variant}_observed"
            f" ≠ verdicts {CASE_ID}_{variant}_observed",
        )
        for variant, verdicts in (("base", [1, 1, 1, 1]), ("twin", [0, 1, 0, 1]))
    ]


RECIPE = replace(_ROOM_RECIPE, proofs=proofs)
