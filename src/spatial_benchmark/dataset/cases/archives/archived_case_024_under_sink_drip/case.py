"""Authoring entry points for the under-sink drip plate."""

from collections.abc import Iterator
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
    CONTROL,
    OPTIONS,
    PRIMARY,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class DripCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    from .diagram import draw_plan

    draw_plan(plan, directory / "world-review.png")


CASE = DripCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, PRIMARY)),
    private_views=tuple(map(view, CONTROL)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1060, 760, 7, 6),
        "realistic": RenderPreset(1272, 912, 10, 6),
        "dressed": RenderPreset(1272, 912, 11, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
