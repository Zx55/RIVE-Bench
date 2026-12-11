"""Public question and cameras for inspection tank and refraction at a split datum."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="immersed_slot_ray_split",
    title="Inspection tank and refraction at a split datum",
    question="Which nozzles send their beams through both inspection slots at the installed tank’s fill level? Select all that apply.",
    options={"A": "Nozzle A", "B": "Nozzle B", "C": "Nozzle C", "D": "Nozzle D"},
    query="immersed_slot_ray_split",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
