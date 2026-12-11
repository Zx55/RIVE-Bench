"""Public question about full-strip simultaneous illumination."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, OPTIONS, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title="Two shutters and one wall",
    question="Which marked strips are completely lit by both lamps at the same time before the shared stop? Each shutter moves steadily. Select all that apply.",
    options=OPTIONS,
    query=CASE_ID,
    geometry=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
