"""Public fitting question for the loaded workshop case."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE

CASE_ID = "upright_loaded_case_openings"
QUESTION = (
    "Which opening can the case on the wheeled carrier pass through if you lift it off "
    "and move it straight through without turning or tilting it?"
)
_BASE = make_case(
    case_id=CASE_ID,
    title="A loaded case through a workshop opening",
    question=QUESTION,
    options={letter: f"Opening {letter}" for letter in "ABCD"},
    query=CASE_ID,
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
CASE = replace(
    _BASE,
    presets=_BASE.presets
    | {"dressed": replace(_BASE.presets["dressed"], width=1550, height=900)},
)
