"""Public question and cameras for two sided loading cut."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="two_sided_loading_cut",
    title="Two sided loading cut",
    question=(
        "Keep the red-barred door shut and follow the joined walkways and one-way arrows. Which marked "
        "doors would cut off the blue store from the yard if closed one at a time? "
        "Select all that apply."
    ),
    options={"A": "Door A", "B": "Door B", "C": "Door C", "D": "Door D"},
    query="two_sided_loading_cut",
    layout=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
