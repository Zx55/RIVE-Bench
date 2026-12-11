"""Public question about stereo registration followed by doorway visibility."""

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
    title="Two high-pier sightings and a doorway",
    question="From which marked eye position can you see the center of the orange ring through the doorway? Keep your eyes at the same height as the ring center.",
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
