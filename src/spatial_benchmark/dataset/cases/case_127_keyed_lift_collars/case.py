"""Release question and room survey configuration."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.mechanical_register import register_renderer
from spatial_benchmark.dataset.authoring.room_survey import create_room_case
from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry
from .profile import PROFILE

CASE = register_renderer(
    create_room_case(
        case_id=CASE_ID,
        title=TITLE,
        question=QUESTION,
        options=OPTIONS,
        query=QUERY,
        geometry=geometry,
        count=len(PROFILE.sources) + 1,
        profile=PROFILE,
        prototype=Path(__file__).parent / "prototype/text_prompt.md",
    )
)
