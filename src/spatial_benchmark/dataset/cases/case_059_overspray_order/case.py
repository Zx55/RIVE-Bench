"""Staged authoring entry point for the screw lift."""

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

from .geometry import OPTIONS, QUESTION
from .layout import CASE_ID, CORE, QUERY, TITLE, layout, private_views, view
from .profile import PROFILE


class OversprayCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def draw_text(case: CaseDefinition, state: Record, root: Path) -> None:
    from .diagram import draw

    draw(case, state, root)


def build(
    state: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(state, request, preset)


CASE = OversprayCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=layout,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(960, 750, 5, 8),
        "realistic": RenderPreset(1810, 1280, 10, 12),
        "dressed": RenderPreset(1810, 1280, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
)


def with_controls() -> OversprayCase:
    return replace(CASE, private_views=private_views())
