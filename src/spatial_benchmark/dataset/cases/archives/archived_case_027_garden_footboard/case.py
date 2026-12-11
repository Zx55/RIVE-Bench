"""Build and export the garden footpath question."""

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
    OPTIONS,
    PRIVATE,
    PUBLIC,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class GardenCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(_case: CaseDefinition, plan: Record, path: Path) -> None:
    from .diagram import plan_image

    plan_image(plan, path / "world-review.png")


CASE = GardenCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, PRIVATE)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1060, 760, 5, 6),
        "realistic": RenderPreset(1484, 1064, 7, 6),
        "dressed": RenderPreset(1484, 1064, 8, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
