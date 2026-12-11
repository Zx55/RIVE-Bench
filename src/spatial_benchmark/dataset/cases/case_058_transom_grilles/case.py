"""Shared build entry points for the transom grilles."""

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


class GrilleCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            r for r in super().captures(stage) if not r.private or r.variant == "base"
        )


def build(plan: Record, request: RenderRequest, preset: RenderPreset) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, _plan: Record, output: Path) -> None:
    from .diagram import draw_plan

    draw_plan(output / "world-review.png")


CASE = GrilleCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(900, 700, 6, 8),
        "realistic": RenderPreset(1600, 1200, 12, 10),
        "dressed": RenderPreset(1600, 1200, 12, 10, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw, build_scene=build),
)


def with_controls() -> GrilleCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA)))
