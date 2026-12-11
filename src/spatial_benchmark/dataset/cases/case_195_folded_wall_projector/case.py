"""Public question about continuous folded-surface illumination."""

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
    title="Continuous tapes across two gallery surfaces",
    question="Which marked tapes are lit across their full surface by the point projector after the test card is removed? The lamp uses one of the two marked sockets. Select all that apply.",
    options=OPTIONS,
    layout=geometry,
    query=CASE_ID,
    source_views=tuple(map(view, ROLES)),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": RenderPreset(850, 520, 5, 5),
        "dressed": RenderPreset(1680, 1060, 12, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
