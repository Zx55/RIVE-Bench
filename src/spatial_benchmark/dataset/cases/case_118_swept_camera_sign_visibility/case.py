"""Public packet definition for the registered camera moves."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import CASE_ID, geometry
from .profile import PROFILE
from .render import build

_CASE = make_case(
    case_id=CASE_ID,
    title="Full-sign visibility during a camera sweep",
    question="For which camera moves are the sightlines from the lens to the entire red sign unobstructed throughout the slide with the fitted riser and mask? Select all that apply.",
    options={c: f"Move {c}" for c in "ABCD"},
    query=CASE_ID,
    layout=geometry,
    count=6,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)

CASE = replace(_CASE, hooks=replace(_CASE.hooks, build_scene=build))
