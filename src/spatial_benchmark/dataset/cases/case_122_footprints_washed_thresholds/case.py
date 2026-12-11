"""Public question and cameras for footprints across washed thresholds."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="footprints_washed_thresholds",
    title="Footprints across washed thresholds",
    question="Following the direction of the interrupted-tread prints from the stripe mat, which marked exits do the trails reach without crossing a closed threshold? Select all that apply.",
    options={"A": "Exit A", "B": "Exit B", "C": "Exit C", "D": "Exit D"},
    query="footprints_washed_thresholds",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
