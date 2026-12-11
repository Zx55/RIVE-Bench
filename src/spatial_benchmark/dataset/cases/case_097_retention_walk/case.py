"""Authoring metadata for the spill basin and dry walkway court case."""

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
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
