"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="Which marked probes can move through their marked stroke without touching a ball inside the cartridge? Each probe follows its own straight bore. Select all that apply.",
    options={"A": "Probe A", "B": "Probe B", "C": "Probe C", "D": "Probe D"},
    query=CASE_ID,
    geometry=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
