"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="The fixed tag is centered along both sighting guides. At which marked stations can you see its center through the installed opening? Select all that apply.",
    options={"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"},
    query=CASE_ID,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
