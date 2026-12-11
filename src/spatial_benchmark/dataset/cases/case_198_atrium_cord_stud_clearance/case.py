"""Public setup and camera roles."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE = make_case(
    case_id="atrium_cord_stud_clearance",
    title="Atrium cord through a silver eyelet",
    question="Which studs intrude into the intended straight cord spans from the fitted socket, through the silver eyelet, to the hook? Select all that apply.",
    options={"A": "Stud A", "B": "Stud B", "C": "Stud C", "D": "Stud D"},
    query="atrium_cord_stud_clearance",
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
