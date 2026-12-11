"""Public question and cameras for split level ball return."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="split_level_ball_return",
    title="Split level ball return",
    question="Which marked starts let a ball roll downhill all the way along continuous rails to the red catch tray without jumping? Select all that apply.",
    options={"A": "Start A", "B": "Start B", "C": "Start C", "D": "Start D"},
    query="split_level_ball_return",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
