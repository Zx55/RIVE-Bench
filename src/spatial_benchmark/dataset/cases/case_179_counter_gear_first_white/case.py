"""Question and authoritative observation pool."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case
from spatial_benchmark.dataset.cases.case_179_counter_gear_first_white.layout import (
    CASE_ID,
    OPTIONS,
    geometry,
)
from spatial_benchmark.dataset.cases.case_179_counter_gear_first_white.profile import (
    PROFILE,
)

CASE = register_renderer(
    create_case(
        case_id=CASE_ID,
        title="Counter gear with gated green receptacle",
        question=(
            "In which setups does the first white strike occur before shutdown, "
            "with exactly one registered green strike before it? "
            "Each marked phase is the forward drive index of that pin's strike "
            "within its period. The signed direction on the working-belt register "
            "applies to both pins. Green registers only while its slot is open. "
            "Select all that apply."
        ),
        options=OPTIONS,
        query=CASE_ID,
        geometry=geometry,
        count=4,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
