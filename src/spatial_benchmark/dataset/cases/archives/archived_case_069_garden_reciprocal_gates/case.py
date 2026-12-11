"""Public question and cameras for garden reciprocal gates."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="garden_reciprocal_gates",
    title="Garden reciprocal gates",
    question="From the striped mat, which marked garden exits can you reach along the paths, pushing each gate only as far as its fixed stop allows? Select all that apply.",
    options={"A": "Exit A", "B": "Exit B", "C": "Exit C", "D": "Exit D"},
    query="garden_reciprocal_gates",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
