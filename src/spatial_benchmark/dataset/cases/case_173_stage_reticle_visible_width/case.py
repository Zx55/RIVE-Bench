"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Stage reticle visible width",
        question=(
            "From the booth mark, which banners have a total visible width, "
            "projected onto the reticle's plane, greater than the reticle's full "
            "width? Add the widths of separated visible parts. Select all that apply."
        ),
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
