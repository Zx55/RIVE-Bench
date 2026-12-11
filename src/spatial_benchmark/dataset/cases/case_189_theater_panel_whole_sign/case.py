"""Render selected panel faces, gated geometry, and the green sign."""

from dataclasses import replace
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import make_case
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from .layout import CASE_ID, OPTIONS, QUESTION, QUERY, TITLE, layout
from .profile import PROFILE

DEFAULT = make_case(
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


def build(
    layout: Record, _request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, preset)


CASE = replace(DEFAULT, hooks=replace(DEFAULT.hooks, build_scene=build))
