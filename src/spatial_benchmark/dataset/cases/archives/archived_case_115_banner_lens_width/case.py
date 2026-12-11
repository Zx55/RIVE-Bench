"""Public benchmark item about perspective width."""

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
    title="Camera dock and banner widths",
    question="When the banners are hung on their matching rails, which spans the greatest horizontal width in the image from the occupied camera socket? The fixed camera faces straight along the aisle.",
    options=OPTIONS,
    layout=geometry,
    query=CASE_ID,
    source_views=tuple(map(view, ROLES)),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": RenderPreset(850, 550, 5, 5),
        "dressed": RenderPreset(1600, 1140, 6, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
