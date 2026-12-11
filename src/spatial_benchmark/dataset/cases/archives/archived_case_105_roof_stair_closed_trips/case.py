"""Public question and cameras for roof stairs and no-repeat round trips."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="roof_stair_closed_trips",
    title="Roof stairs and no-repeat round trips",
    question="Using only stairs and landings, which marked stops can you visit on a round trip from the striped roof mat without using any stair more than once? Select all that apply.",
    options={"A": "Stop A", "B": "Stop B", "C": "Stop C", "D": "Stop D"},
    query="roof_stair_closed_trips",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
