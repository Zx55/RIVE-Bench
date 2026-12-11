"""Public question and cameras for dock receiver working-strip shade."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import geometry
from .profile import PROFILE
from .render import build_scene

CASE = make_case(
    case_id="dock_receiver_shaded_strip",
    title="Dock receiver working-strip shade",
    question="In which setups is more than half of the marked working strip shaded under direct overhead light?",
    options={"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"},
    query="dock_receiver_shaded_strip",
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)

CASE = replace(CASE, hooks=replace(CASE.hooks, build_scene=build_scene))
