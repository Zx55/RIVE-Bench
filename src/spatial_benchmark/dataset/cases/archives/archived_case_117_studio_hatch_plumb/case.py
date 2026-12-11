"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="studio_hatch_plumb",
    title="Hatch over an art studio",
    question="Which marked mat lies directly below the round hatch?",
    options={"A": "Mat A", "B": "Mat B", "C": "Mat C", "D": "Mat D"},
    query="studio_hatch_plumb",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
