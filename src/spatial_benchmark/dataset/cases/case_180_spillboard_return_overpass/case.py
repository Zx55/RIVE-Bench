"""Public question and cameras for spillboard and independent return channels."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="spillboard_return_overpass",
    title="Spillboard and independent return channels",
    question="When the lower spillboard is shut, which beds will still receive water? Select all that apply.",
    options={"A": "Bed A", "B": "Bed B", "C": "Bed C", "D": "Bed D"},
    query="spillboard_return_overpass",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
