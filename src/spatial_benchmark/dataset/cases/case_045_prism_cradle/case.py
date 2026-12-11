"""Staged shared authoring entry point for the prism cradle."""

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
    OPTIONS,
    QUESTION,
    QUERY,
    RELEASE,
    TITLE,
    geometry,
    private_views,
    view,
)
from .profile import PROFILE


class PrismCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def draw_text(case: CaseDefinition, layout: Record, root: Path) -> None:
    from .diagram import draw

    draw(case, layout, root)


def render_session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = PrismCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, RELEASE)),
    presets={
        "prototype": RenderPreset(960, 760, 4, 10),
        "realistic": RenderPreset(1480, 1120, 12, 12),
        "dressed": RenderPreset(1480, 1120, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=render_session),
)


def with_controls() -> PrismCase:
    return replace(CASE, private_views=private_views())
