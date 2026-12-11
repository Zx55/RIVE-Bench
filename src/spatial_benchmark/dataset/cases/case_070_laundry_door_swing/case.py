"""Standard pipeline entry points for the laundry door sweep."""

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
    PUBLIC,
    QUERY,
    QUESTION,
    ROOM_CONTROL,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class LaundryCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


def draw(case: CaseDefinition, plan: Record, directory: Path) -> None:
    from .diagram import draw_plan

    draw_plan(plan, directory / "world-review.png")


CASE = LaundryCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, (4, *ROOM_CONTROL))),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    supports_extra_clutter=True,
    presets={
        "prototype": RenderPreset(1060, 760, 8, 6),
        "realistic": RenderPreset(1325, 950, 13, 6),
        "dressed": RenderPreset(1325, 950, 15, 6, background_clutter=True),
    },
    difficulty_profile=PROFILE,
)
