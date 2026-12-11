"""Binds original RGB meter readings to exact case verdicts."""

from dataclasses import replace
from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_153_ratchet_slack_second_reach.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)
from spatial_benchmark.verification.lean.terms import theorem

_BASE_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    observed = f"{CASE_ID}_base_observed"
    return [
        *_BASE_RECIPE.proofs(geometry, answers, evidence),
        theorem(
            f"{CASE_ID}_base_stop_only_shortcut",
            f"stopOnly {observed} = [1, 0, 1, 1] ∧ stopOnly {observed} ≠ verdicts {observed}",
        ),
    ]


RECIPE = replace(_BASE_RECIPE, proofs=proofs)
