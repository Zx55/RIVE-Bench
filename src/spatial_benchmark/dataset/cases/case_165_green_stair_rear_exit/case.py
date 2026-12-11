"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="From which stops on the green-handrail landing can you see the full width of the marked exit sign? Use the section at sign height. Select all that apply.",
    options={"A": "Stop A", "B": "Stop B", "C": "Stop C", "D": "Stop D"},
    query=CASE_ID,
    geometry=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
