"""Public question and cameras for mesh screen reading seat."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="mesh_screen_reading_seat",
    title="Mesh screen reading seat",
    question="From which marked seat can you see the entire red label through both rectangular openings? Take your eye position from the striped mark of each seat. Choose one.",
    options={"A": "Seat A", "B": "Seat B", "C": "Seat C", "D": "Seat D"},
    query="mesh_screen_reading_seat",
    layout=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
