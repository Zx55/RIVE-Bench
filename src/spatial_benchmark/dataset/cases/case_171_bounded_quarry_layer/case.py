"""Public inputs and calibrated camera contract."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, TITLE, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title=TITLE,
    question="Which straight segments between the paired survey bolts cross the part of the layer inside the marked survey square? Use the layer touched by the pale seam. Select all that apply.",
    options={"A": "Pair A", "B": "Pair B", "C": "Pair C", "D": "Pair D"},
    query=CASE_ID,
    geometry=geometry,
    count=7,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
