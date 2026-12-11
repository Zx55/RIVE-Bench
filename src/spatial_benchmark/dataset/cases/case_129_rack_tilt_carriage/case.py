"""Definition of the rack-driven tilt carriage exhibit."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import create_case

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry
from .profile import PROFILE

CASE = create_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    geometry=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
