"""Entry point for staged tide-mark vat captures."""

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

from .geometry import OPTIONS, QUESTION
from .layout import CASE_ID, CORE, QUERY, TITLE, layout, private_views, view
from .profile import PROFILE


class TroughCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def draw_text(case: CaseDefinition, scene: Record, root: Path) -> None:
    from .diagram import draw

    draw(case, scene, root)


def render_session(
    scene: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(scene, request, preset)


CASE = TroughCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=layout,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(960, 760, 6, 10),
        "realistic": RenderPreset(1480, 1110, 12, 12),
        "dressed": RenderPreset(1480, 1110, 14, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=render_session),
)


def with_controls() -> TroughCase:
    return replace(CASE, private_views=private_views())
