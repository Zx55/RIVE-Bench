"""Public item for continuous two-leg mirror visibility."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, RELEASE, geometry, view
from .profile import PROFILE


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = CaseDefinition(
    id=CASE_ID,
    title="Green tag and the fitted return shield",
    question=(
        "On which marked walks does the center of the green tag stay visible in the mirror the entire way? "
        "Follow the fixed eye rail at the tag’s height. The mirror and both opaque panels span that height. Select all that apply."
    ),
    options=OPTIONS,
    layout=geometry,
    query=CASE_ID,
    source_views=tuple(map(view, RELEASE)),
    private_views=tuple(map(view, (6, 7, 8))),
    hooks=CaseHooks(build_scene=render),
    presets={
        "prototype": RenderPreset(1100, 680, 5, 5),
        "dressed": RenderPreset(2440, 1300, 8, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
