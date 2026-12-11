"""Native photographs of the closed kiosk sleeve and mounting hardware."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, layout
from .profile import PROFILE

AUTHORING = make_case(
    case_id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=layout,
    count=5,
    profile=PROFILE,
    prototype=Path(__file__).with_name("prototype") / "text-prototype.md",
)
NATIVE = replace(AUTHORING.presets["dressed"], width=1700, height=1050)


def build(
    config: Record, _request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(config, preset)


CASE = replace(
    AUTHORING,
    presets={**AUTHORING.presets, "dressed": NATIVE},
    hooks=replace(AUTHORING.hooks, build_scene=build),
)
