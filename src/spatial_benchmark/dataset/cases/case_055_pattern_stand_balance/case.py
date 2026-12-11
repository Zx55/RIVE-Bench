"""Dataset authoring entry point for the pattern stand checks."""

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
    EXTRA,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class PatternCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            row
            for row in super().captures(stage)
            if not row.private or row.variant == "base"
        )


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def diagram(_case: CaseDefinition, _layout: Record, output: Path) -> None:
    from .diagram import draw

    draw(output / "world-review.png")


CASE = PatternCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(900, 700, 5, 8),
        "realistic": RenderPreset(1700, 1300, 12, 10),
        "dressed": RenderPreset(1700, 1300, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=diagram, build_scene=build),
)


def with_controls() -> PatternCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA)))
