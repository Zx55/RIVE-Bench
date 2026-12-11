"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_175_film_gate_episodes.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_175_film_gate_episodes.profile import PROFILE

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Film gate episodes",
        question="At which stations is the marker recorded during exactly two separate intervals before the carriage stops? It is recorded only where an open slit and an enabled span overlap. Select all that apply.",
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
