"""Frozen scene definition and review-enabled camera list."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.archives.archived_case_091_belt_probe_registration.layout import (
    CASE_ID,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
)
from spatial_benchmark.dataset.cases.archives.archived_case_091_belt_probe_registration.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title=TITLE,
        question=QUESTION,
        options=OPTIONS,
        query=QUERY,
        geometry=geometry,
        count=3,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
