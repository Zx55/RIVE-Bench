"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="courtyard_equalization_plinth",
    title="Courtyard pool equalization around a fixed plinth",
    question="Which marked points will be underwater after the bottom gate opens and the water settles? Select all that apply.",
    options={"A": "Mark A", "B": "Mark B", "C": "Mark C", "D": "Mark D"},
    query="courtyard_equalization_plinth",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
