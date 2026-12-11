"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="Looking from the marked sight, which opening centers can you see through both fitted panels? Select all that apply.",
    options={"A": "Center A", "B": "Center B", "C": "Center C", "D": "Center D"},
    query=CASE_ID,
    geometry=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
