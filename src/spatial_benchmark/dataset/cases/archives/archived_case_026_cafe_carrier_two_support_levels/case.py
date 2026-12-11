"""A carrier enters the complete upper slots or stops at the higher pads."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case

from .layout import CASE_ID, OPTIONS, geometry
from .profile import PROFILE

_BASE = make_case(
    case_id=CASE_ID,
    title="Café carrier and two visible support levels",
    question="Center the red-grip carrier over a basket with the grip facing away from the serving ledge. Lower it level. Which stack rises above the ledge?",
    options=OPTIONS,
    query=CASE_ID,
    layout=geometry,
    count=4,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
CASE = replace(
    _BASE,
    presets=_BASE.presets
    | {"dressed": replace(_BASE.presets["dressed"], width=1960, height=1380)},
)
