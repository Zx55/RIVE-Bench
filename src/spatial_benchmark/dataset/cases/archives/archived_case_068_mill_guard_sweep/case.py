"""Public question and cameras for mill guard sweep."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="mill_guard_sweep",
    title="Mill guard sweep",
    question="Which marked knobs does the red handle touch during the shorter swing between its two stops? Test each knob separately. Select all that apply.",
    options={"A": "Knob A", "B": "Knob B", "C": "Knob C", "D": "Knob D"},
    query="mill_guard_sweep",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
