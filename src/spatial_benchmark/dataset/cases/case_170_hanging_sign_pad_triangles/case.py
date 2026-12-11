"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="Which set of three equal-height pads can hold the sign level without tipping when it is laid face-up as shown? Consider the sign alone. Choose one.",
    options={"A": "Pad set A", "B": "Pad set B", "C": "Pad set C", "D": "Pad set D"},
    query=CASE_ID,
    geometry=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
