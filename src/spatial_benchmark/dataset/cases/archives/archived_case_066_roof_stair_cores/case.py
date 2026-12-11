"""Public question and cameras for roof stair cores."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="roof_stair_cores",
    title="Roof stair cores",
    question="Which exits can you reach from the blue landing by taking exactly two stair flights, a striped one followed by a plain one? Select all that apply.",
    options={"A": "Exit A", "B": "Exit B", "C": "Exit C", "D": "Exit D"},
    query="roof_stair_cores",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
