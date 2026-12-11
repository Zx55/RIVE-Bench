"""Authoring entry point for the pavilion target frame case."""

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
    EXTRA_CAPTURES,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class PavilionCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        captures = tuple(super().captures(stage))
        yield from (capture for capture in captures if not capture.private)
        yield from (
            capture
            for capture in captures
            if capture.private and capture.variant == "base"
        )


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def diagram(_case: CaseDefinition, layout: Record, root: Path) -> None:
    from .diagram import draw

    draw(root, layout)


CASE = PavilionCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(900, 700, 6, 8),
        "realistic": RenderPreset(1500, 1120, 12, 12),
        "dressed": RenderPreset(1500, 1120, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=diagram, build_scene=build),
)


def with_controls() -> PavilionCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA_CAPTURES)))
