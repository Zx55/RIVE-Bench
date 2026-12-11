"""Public question and cameras for service wing gate cut."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="service_wing_gate_cut",
    title="Service wing gate cut",
    question="Starting at the striped mat and following the arrows, which gates could you close, one at a time, so that the clean room is still reachable but the storage room is not? Select all that apply.",
    options={"A": "Gate A", "B": "Gate B", "C": "Gate C", "D": "Gate D"},
    query="service_wing_gate_cut",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
