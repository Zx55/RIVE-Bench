"""Public question for physical simultaneous keyhole release."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, geometry
from .profile import PROFILE


def build(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(config, preset)


_BASE = make_case(
    case_id=CASE_ID,
    title="A shelf through both keyholes",
    question="Slide a shelf sideways, then pull it straight away from the wall without turning or lifting it. Which shelf can come off?",
    options=OPTIONS,
    query=CASE_ID,
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
CASE = replace(
    _BASE,
    presets=_BASE.presets
    | {"dressed": replace(_BASE.presets["dressed"], width=1950, height=2690)},
    hooks=replace(_BASE.hooks, build_scene=build),
)
