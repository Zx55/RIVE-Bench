"""Standard authoring entry points for the terrace taper roller."""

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

from .geometry import CORE, OPTIONS, QUESTION
from .layout import CASE_ID, EXTRA, QUERY, TITLE, geometry, view
from .profile import PROFILE


class RollerCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        yield from (
            x for x in super().captures(stage) if x.variant == "base" or not x.private
        )


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, _plan: Record, directory: Path) -> None:
    from .diagram import draw_plan

    draw_plan(directory / "world-review.png")


CASE = RollerCase(
    id=CASE_ID,
    title=TITLE,
    query=QUERY,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    source_views=tuple(map(view, CORE)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1000, 700, 5, 10),
        "realistic": RenderPreset(1600, 1120, 9, 12),
        "dressed": RenderPreset(1600, 1120, 11, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)


def with_controls() -> RollerCase:
    return replace(CASE, private_views=tuple(map(view, EXTRA)))
