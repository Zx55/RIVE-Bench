"""Use the shared authoring loop for the contact die's physical scenes."""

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

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, geometry, private_views, view
from .profile import PROFILE


class DieCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from .diagram import diagram

    diagram(case, layout, output)


CASE = DieCase(
    id=CASE_ID,
    title="Contact die rolling fixture",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, range(1, 8))),
    presets={
        "prototype": RenderPreset(900, 730, 6, 8),
        "realistic": RenderPreset(1536, 1260, 12, 10),
        "dressed": RenderPreset(1536, 1260, 12, 10, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
)


def with_controls(full: bool) -> DieCase:
    return replace(CASE, private_views=private_views(full))
