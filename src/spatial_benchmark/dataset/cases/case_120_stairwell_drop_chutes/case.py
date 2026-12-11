"""Public question and cameras for stairwell drop chutes."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="stairwell_drop_chutes",
    title="Stairwell drop chutes",
    question="Drop the brass puck straight down through each lettered slot in turn. For which slots does it reach the matching bin without hitting a shelf? Select all that apply.",
    options={"A": "Slot A", "B": "Slot B", "C": "Slot C", "D": "Slot D"},
    query="stairwell_drop_chutes",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
