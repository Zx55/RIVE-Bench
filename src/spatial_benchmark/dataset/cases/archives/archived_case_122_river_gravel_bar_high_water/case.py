"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="river_gravel_bar_high_water",
    title="Gravel bars under a river gauge",
    question="At the shown river level, which marked bars can be reached on dry ground from the striped rock? Select all that apply.",
    options={"A": "Bar A", "B": "Bar B", "C": "Bar C", "D": "Bar D"},
    query="river_gravel_bar_high_water",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
