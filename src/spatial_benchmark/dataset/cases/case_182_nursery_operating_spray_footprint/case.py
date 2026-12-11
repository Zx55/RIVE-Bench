"""Public question and cameras for nursery spray footprint and keyed shelf."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="nursery_operating_spray_footprint",
    title="Nursery spray footprint and keyed shelf",
    question="If the nozzle is fitted to its operating shelf, which trays lie entirely within its marked spray footprint? Select all that apply.",
    options={"A": "Tray A", "B": "Tray B", "C": "Tray C", "D": "Tray D"},
    query="nursery_operating_spray_footprint",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
