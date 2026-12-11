"""Registered optical bench case with five released camera roles."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from .layout import (
    CASE_ID,
    CONTROLS,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    VIEWS,
    geometry,
    view,
)
from .profile import PROFILE
from .prototype.visual import PRESET as PROTOTYPE_PRESET


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = CaseDefinition(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, VIEWS)),
    private_views=tuple(view(int(key)) for key in CONTROLS),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": PROTOTYPE_PRESET,
        "dressed": RenderPreset(1280, 720, 12, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
