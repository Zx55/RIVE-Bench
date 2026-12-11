"""Release question and room survey configuration."""

from dataclasses import replace
from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_case
from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry
from .profile import PROFILE

_CASE = create_room_case(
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

CASE = replace(
    _CASE,
    presets=_CASE.presets
    | {
        "dressed": replace(_CASE.presets["dressed"], width=1500, height=960),
    },
)
