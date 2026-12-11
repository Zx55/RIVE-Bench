"""Public question and cameras for closed lifting frame and hanging loops."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="closed_lift_frame_linkage",
    title="Closed lifting frame and hanging loops",
    question="Which closed loops are threaded onto the frame held by the lifting hook? Select all that apply.",
    options={"A": "Loop A", "B": "Loop B", "C": "Loop C", "D": "Loop D"},
    query="closed_lift_frame_linkage",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
