"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_176_striker_vane_first_hit.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_176_striker_vane_first_hit.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Striker vane first hit",
        question="In which setups does the arm hit both amber and blue during one turn, with its first amber hit before its first blue hit? Select all that apply.",
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
