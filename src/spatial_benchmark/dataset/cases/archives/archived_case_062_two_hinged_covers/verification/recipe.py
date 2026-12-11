"""Extract witnessed grid cells from the original Blender exposures."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_062_two_hinged_covers.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)
from spatial_benchmark.verification.lean.terms import theorem

_SURVEY = create_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)


def prove(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    base = f"{CASE_ID}_base_observed"
    twin = f"{CASE_ID}_twin_observed"
    return [
        *_SURVEY.proofs(geometry, answers, evidence),
        theorem(
            f"{CASE_ID}_without_installed_frame_same_observations",
            f"withoutInstalledFrame {base} = withoutInstalledFrame {twin}",
        ),
        theorem(
            f"{CASE_ID}_without_installed_frame_different_verdicts",
            f"verdicts {base} ≠ verdicts {twin}",
        ),
    ]


RECIPE = replace(_SURVEY, proofs=prove)
