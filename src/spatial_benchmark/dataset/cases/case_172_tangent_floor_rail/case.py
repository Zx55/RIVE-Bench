"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_172_tangent_floor_rail.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_172_tangent_floor_rail.profile import PROFILE

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Tangent floor rail",
        question="Which table placements leave the complete circular rail clear of the entire tabletop footprint? The rail follows the fitted starter tangent and passes through the marked socket. Select all that apply.",
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
