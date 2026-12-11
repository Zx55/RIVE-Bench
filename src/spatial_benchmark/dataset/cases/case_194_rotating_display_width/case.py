"""Public question about the widest silhouette across a continuous turn."""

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
    title="Display case and fitted turntable stop",
    question="Which pairs of marks contain the entire cabinet silhouette throughout the turn to the fitted stop? Align the cabinet rotation axis to the rack zero. Use a front view with parallel sightlines. Select all that apply.",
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
