"""Public question and cameras for crossed runners and tray foot contacts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="crossed_runner_floor_contacts",
    title="Crossed runners and tray foot contacts",
    question="With the striped prop removed and everything else held fixed, which trays still connect to the floor through their stands? Select all that apply.",
    options={"A": "Tray A", "B": "Tray B", "C": "Tray C", "D": "Tray D"},
    query="crossed_runner_floor_contacts",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
