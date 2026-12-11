"""Public stereo item with two independently necessary source rays."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, HELD, OPTIONS, RELEASE, RESOLUTION, geometry, view
from .profile import PROFILE


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = CaseDefinition(
    id=CASE_ID,
    title="Doorway and two raised-pier sightings",
    question=(
        "From which marked eye position can you see the center of the suspended orange ring through the doorway? "
        "Keep your eyes at the height of the ring’s center."
    ),
    options=OPTIONS,
    layout=geometry,
    query=CASE_ID,
    source_views=tuple(map(view, RELEASE)),
    private_views=tuple(map(view, HELD)),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": RenderPreset(1080, 490, 5, 6),
        "dressed": RenderPreset(*RESOLUTION, 10, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
