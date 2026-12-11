"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="Which marked tab centers line up with the fixed slit when the cassette is seated? Select all that apply.",
    options={"A": "Tab A", "B": "Tab B", "C": "Tab C", "D": "Tab D"},
    query=CASE_ID,
    geometry=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
