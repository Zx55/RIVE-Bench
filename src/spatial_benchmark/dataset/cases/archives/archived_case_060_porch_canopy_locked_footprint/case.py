"""Coverage comparison for the installed rigid canopy."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, geometry
from .profile import PROFILE


def build(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(config, preset)


_BASE = make_case(
    case_id=CASE_ID,
    title="Mats under a locked porch canopy",
    question="Which marked mat is entirely under the fitted canopy?",
    options={letter: f"Mat {letter}" for letter in "ABCD"},
    query=CASE_ID,
    layout=geometry,
    count=3,
    profile=PROFILE,
    prototype=Path(__file__).parent / "prototype/text_prompt.md",
)
CASE = replace(
    _BASE,
    presets=_BASE.presets
    | {"dressed": replace(_BASE.presets["dressed"], width=1510, height=945)},
    hooks=replace(_BASE.hooks, build_scene=build),
)
