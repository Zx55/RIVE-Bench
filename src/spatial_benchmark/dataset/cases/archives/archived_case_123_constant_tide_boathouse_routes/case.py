"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="constant_tide_boathouse_routes",
    title="One tide level for an entire boathouse route",
    question="With the pictured rig fitted, which routes can the boat complete at one constant tide level within the marked range? Choose a level separately for each route. Select all that apply.",
    options={"A": "Route A", "B": "Route B", "C": "Route C", "D": "Route D"},
    query="constant_tide_boathouse_routes",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
