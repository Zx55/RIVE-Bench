"""Public question and cameras for lake shed guide rope."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="lake_shed_guide_rope",
    title="Lake shed guide rope",
    question=(
        "Starting from the white eye, the line must follow the pictured guide, including its vertical run. "
        "Which hooks can the line reach without stretching? Test each guide separately and leave any slack "
        "beside the hook. Select all that apply."
    ),
    options={"A": "Hook A", "B": "Hook B", "C": "Hook C", "D": "Hook D"},
    query="lake_shed_guide_rope",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
