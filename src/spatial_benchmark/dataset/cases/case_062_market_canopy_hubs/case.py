"""Shared dataset entry points for the market canopy hubs."""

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


class CanopyCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            cap
            for cap in super().captures(stage)
            if not cap.private or cap.variant == "base"
        )


def build(plan: Record, request: RenderRequest, preset: RenderPreset) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, _plan: Record, output: Path) -> None:
    from .diagram import draw_development

    draw_development(output / "world-review.png")


CASE = CanopyCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(900, 650, 6, 4),
        "realistic": RenderPreset(1560, 1050, 10, 12),
        "dressed": RenderPreset(1560, 1050, 10, 12, background_clutter=True),
    },
    hooks=CaseHooks(draw_text=draw, build_scene=build),
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)


def with_controls() -> CanopyCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA)))
