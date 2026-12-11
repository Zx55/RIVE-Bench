"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="park_step_free_lanes",
    title="Step-free lanes in a planted park",
    question="Which bench can a wheeled bin reach from the striped mat along the paving without crossing a step?",
    options={"A": "Bench A", "B": "Bench B", "C": "Bench C", "D": "Bench D"},
    query="park_step_free_lanes",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
