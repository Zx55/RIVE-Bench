"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="installation_cord_closed_rings",
    title="Closed cord through perpendicular gallery rings",
    question="Which rings are individually linked to the closed blue cord, so that each indicated ring and the cord cannot be separated while both stay closed? Select all that apply.",
    options={"A": "Ring A", "B": "Ring B", "C": "Ring C", "D": "Ring D"},
    query="installation_cord_closed_rings",
    layout=geometry,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
