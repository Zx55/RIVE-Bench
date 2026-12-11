"""Prepare, render and review the physical inspection rack."""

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
    OPTIONS,
    PRIVATE,
    PUBLIC,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class RackCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for cap in super().captures(stage):
            if cap.variant == "base" or not cap.private:
                yield cap


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = RackCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, PRIVATE)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1080, 780, 5, 6),
        "realistic": RenderPreset(1512, 1092, 7, 6),
        "dressed": RenderPreset(1512, 1092, 8, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
