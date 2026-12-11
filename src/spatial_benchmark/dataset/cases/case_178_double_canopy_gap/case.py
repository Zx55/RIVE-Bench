"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_178_double_canopy_gap.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_178_double_canopy_gap.profile import PROFILE

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Gap between two moving shades",
        question="Which round floor labels stay fully covered as the canopy crank turns from its positive horizontal axis toward its positive vertical axis? The two shades extend inward from opposite rails. Select all that apply.",
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
