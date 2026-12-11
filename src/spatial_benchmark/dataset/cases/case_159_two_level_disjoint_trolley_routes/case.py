"""Paired trolley paths under the service mezzanine."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry
from .profile import PROFILE

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title=TITLE,
        question=QUESTION,
        options=OPTIONS,
        query=QUERY,
        geometry=geometry,
        count=7,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
