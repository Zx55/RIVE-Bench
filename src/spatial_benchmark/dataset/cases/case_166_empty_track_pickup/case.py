"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="The parked pickup cable goes through one of the two branches shown. Which tray is directly under the pickup? Select all that apply.",
    options={"A": "Tray A", "B": "Tray B", "C": "Tray C", "D": "Tray D"},
    query=CASE_ID,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
