"""Native authoring and verification protocol for the stencil light."""

from collections.abc import Iterator
from typing import Self

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .diagram import draw
from .layout import (
    CASE_ID,
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class StencilShadow(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for cap in super().captures(stage):
            if cap.variant == "base" or not cap.private:
                yield cap


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = StencilShadow(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, CONTROLS)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1052, 754, 7, 6),
        "realistic": RenderPreset(1472, 1056, 10, 6),
        "dressed": RenderPreset(1472, 1056, 12, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
