"""Shared case entry points for the bead-shop hoop fixture."""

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
    QUESTION,
    QUERY,
    TITLE,
    geometry,
    private_views,
    view,
)
from .profile import PROFILE


class HoopCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def draw_text(case: CaseDefinition, layout: Record, root: Path) -> None:
    from .diagram import draw

    draw(case, layout, root)


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = HoopCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, (*CORE, 5))),
    presets={
        "prototype": RenderPreset(1000, 800, 6, 8),
        "realistic": RenderPreset(1600, 1240, 12, 10),
        "dressed": RenderPreset(1600, 1240, 12, 10, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
)


def with_controls() -> HoopCase:
    return replace(CASE, private_views=private_views())
