"""Public folded-tank benchmark packet."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_case

from .layout import CASE_ID, geometry
from .profile import PROFILE

CASE = create_room_case(
    case_id=CASE_ID,
    title="Wet and dry regions on connected folded tank floors",
    question="Fill the initially dry tank to its connected overflow. Which mats have both wet and dry areas? The mats lie flush with the floor. Select all that apply.",
    options={c: f"Mat {c}" for c in "ABCD"},
    query=CASE_ID,
    geometry=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
