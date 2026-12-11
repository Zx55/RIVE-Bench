"""Shared case entry point for the scenery workshop trolley."""

from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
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


class TrolleyCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from .diagram import draw

    draw(case, layout, output)


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = TrolleyCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(1200, 1008, 8, 10),
        "realistic": RenderPreset(1600, 1344, 16, 12),
        "dressed": RenderPreset(1600, 1344, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
)


def with_controls() -> TrolleyCase:
    return replace(CASE, private_views=private_views())
