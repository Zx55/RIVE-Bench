"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="split_rain_garden_test",
    title="Two rain-garden beds beside a test well",
    question="The test well is held at the pictured water level. Which marked pad will be underwater after the valve is opened and the water settles?",
    options={"A": "Pad A", "B": "Pad B", "C": "Pad C", "D": "Pad D"},
    query="split_rain_garden_test",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
