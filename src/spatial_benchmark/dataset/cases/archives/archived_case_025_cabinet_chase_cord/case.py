"""Shared release pipeline entry points for the service cabinet."""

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
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class ChaseCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def diagram(_case: CaseDefinition, plan: Record, directory: Path) -> None:
    from .diagram import plan_image

    plan_image(plan, directory / "world-review.png")


CASE = ChaseCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, CONTROLS)),
    hooks=CaseHooks(draw_text=diagram, build_scene=render),
    presets={
        "prototype": RenderPreset(1060, 760, 7, 6),
        "realistic": RenderPreset(1484, 1064, 9, 6),
        "dressed": RenderPreset(1484, 1064, 10, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
