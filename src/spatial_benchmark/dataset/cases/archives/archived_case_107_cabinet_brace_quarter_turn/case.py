"""Public question and cameras for cabinet brace and swept box clearance."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="cabinet_brace_quarter_turn",
    title="Cabinet brace and swept box clearance",
    question="Which boxes can make the marked quarter-turn about their centers without touching the brace inside the cabinet? Select all that apply.",
    options={"A": "Box A", "B": "Box B", "C": "Box C", "D": "Box D"},
    query="cabinet_brace_quarter_turn",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
