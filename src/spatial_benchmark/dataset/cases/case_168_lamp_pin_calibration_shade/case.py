"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="In the pictured vertical section, which marked flag spans are fully lit after fitting the shade? Keep the lamp fixed. Select all that apply.",
    options={"A": "Flag A", "B": "Flag B", "C": "Flag C", "D": "Flag D"},
    query=CASE_ID,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
