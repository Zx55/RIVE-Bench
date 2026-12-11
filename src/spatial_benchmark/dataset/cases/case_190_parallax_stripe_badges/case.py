"""Public question about marked badge centers under lateral parallax."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, ROLES, geometry, view
from .profile import PROFILE


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = CaseDefinition(
    id=CASE_ID,
    title="Striped pane and badges",
    question="Which badge center is hidden by the opaque stripe from socket 2 at the same eye height as the first view?",
    options=OPTIONS,
    layout=geometry,
    query=CASE_ID,
    source_views=tuple(map(view, ROLES)),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": RenderPreset(850, 520, 5, 5),
        "dressed": RenderPreset(1540, 950, 6, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
