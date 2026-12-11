"""Authoring hooks for the staged CPU sightbank case."""

from collections.abc import Iterator
from dataclasses import replace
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


class SightbankCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            capture for capture in super().captures(stage) if capture.variant == "base"
        )


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = SightbankCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(view(role) for role in range(1, 6)),
    presets={
        "prototype": RenderPreset(1000, 792, 8, 6, background_clutter=True),
        "realistic": RenderPreset(1600, 1266, 12, 12),
        "dressed": RenderPreset(1600, 1266, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
)


def with_controls() -> SightbankCase:
    return replace(CASE, private_views=alternate_views())
