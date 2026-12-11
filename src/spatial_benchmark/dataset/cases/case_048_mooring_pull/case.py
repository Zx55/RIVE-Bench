"""Repository case hooks for the quay load test."""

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

from .layout import (
    CASE_ID,
    CORE,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    private_views,
    view,
)
from .profile import PROFILE
from .diagram import draw_text


class QuayCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = QuayCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(1200, 950, 6, 10),
        "realistic": RenderPreset(1600, 1266, 12, 12),
        "dressed": RenderPreset(1600, 1266, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(build_scene=build, draw_text=draw_text),
)


def with_controls() -> QuayCase:
    return replace(CASE, private_views=private_views())
