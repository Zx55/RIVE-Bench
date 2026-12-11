"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.archives.archived_case_102_high_shelf_parallax.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.archives.archived_case_102_high_shelf_parallax.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="High-shelf parallax",
        question="From which pair of mats do the crate marks reverse left-to-right order while both marks stay visible from both mats? Select all that apply.",
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
