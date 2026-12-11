"""Authoring hooks for the staged CPU headland approach case."""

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

from .diagram import draw_text
from .layout import (
    CASE_ID,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    alternate_views,
    geometry,
    view,
)


from .profile import PROFILE


class HeadlandCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base" and stage == "dressed":
                yield capture


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = HeadlandCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(view(role) for role in range(1, 6)),
    private_views=alternate_views(),
    presets={
        "prototype": RenderPreset(960, 760, 6, 7, background_clutter=True),
        "realistic": RenderPreset(1560, 1235, 11, 14),
        "dressed": RenderPreset(1560, 1235, 11, 14, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
)
