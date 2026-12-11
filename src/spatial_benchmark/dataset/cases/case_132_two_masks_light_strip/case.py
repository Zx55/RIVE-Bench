"""Release question and calibrated optical survey."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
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

# This setup reads four separate lips across long transverse scales.
dressed = CASE.presets["dressed"]
CASE = replace(
    CASE,
    presets=CASE.presets
    | {"dressed": replace(dressed, width=2 * dressed.width, height=2 * dressed.height)},
)
