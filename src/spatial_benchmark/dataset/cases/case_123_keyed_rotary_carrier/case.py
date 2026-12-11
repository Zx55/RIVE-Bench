"""Frozen scene definition and review-enabled camera list."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_123_keyed_rotary_carrier.layout import (
    CASE_ID,
    OPTIONS,
    QUESTION,
    TITLE,
    geometry,
)
from spatial_benchmark.dataset.cases.case_123_keyed_rotary_carrier.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title=TITLE,
        question=QUESTION,
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=5,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
