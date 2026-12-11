"""Dataset build and render hooks for the basin tests."""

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

from .geometry import OPTIONS, QUESTION, ROLES
from .layout import CASE_ID, EXTRA, QUERY, TITLE, geometry, view
from .profile import PROFILE


class BasinCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            cap
            for cap in super().captures(stage)
            if cap.variant == "base" or not cap.private
        )


def build(plan: Record, request: RenderRequest, preset: RenderPreset) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, _plan: Record, output: Path) -> None:
    from .diagram import diagram

    diagram(output / "world-review.png")


CASE = BasinCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, ROLES)),
    hooks=CaseHooks(draw_text=draw, build_scene=build),
    presets={
        "prototype": RenderPreset(900, 640, 5, 10),
        "realistic": RenderPreset(1600, 1100, 11, 12),
        "dressed": RenderPreset(1600, 1100, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)


def with_controls() -> BasinCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA)))
