"""Authoring entry point for RGB samples of a sleeved resin billet."""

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
    ADDITIONAL_CONTROLS,
    CASE_ID,
    CONTROLS,
    CORE,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class ResinCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        captures = tuple(super().captures(stage))
        yield from (capture for capture in captures if not capture.private)
        yield from (
            capture
            for capture in captures
            if capture.private and capture.variant == "base"
        )


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def diagram(case: CaseDefinition, layout: Record, root: Path) -> None:
    from .diagram import draw

    draw(root, layout)


CASE = ResinCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, CORE)),
    presets={
        "prototype": RenderPreset(1000, 820, 4, 6),
        "realistic": RenderPreset(1600, 1390, 12, 12),
        "dressed": RenderPreset(1600, 1390, 12, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=diagram, build_scene=build),
)


def with_controls(all_views: bool = False) -> ResinCase:
    ids = (*CONTROLS, *ADDITIONAL_CONTROLS) if all_views else tuple(CONTROLS)
    return replace(CASE, private_views=tuple(map(view, ids)))
