"""Public question and cameras for archive case turn bays."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="archive_case_turn_bays",
    title="Archive case turn bays",
    question="Roll the glass case flat from its striped mat, with no lifting or steps. It can turn a quarter turn only on a round metal turntable. Which marked rooms can it reach? Select all that apply.",
    options={"A": "Room A", "B": "Room B", "C": "Room C", "D": "Room D"},
    query="archive_case_turn_bays",
    layout=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
