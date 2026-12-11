"""Authoring metadata and shared camera pipeline hooks for the sculpture pointer workshop."""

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

from .layout import CASE_ID, OPTIONS, PRIVATE, QUERY, QUESTION, TITLE, geometry, view
from .profile import PROFILE


class SculpturePointerCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw(_case: CaseDefinition, _layout: Record, root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "text-prototype.md").write_text(
        (Path(__file__).parent / "prototype/text_prompt.md").read_text()
    )


CASE = SculpturePointerCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, (1, 2, 3, 4))),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(900, 650, 6, 6),
        "realistic": RenderPreset(1200, 800, 9, 8),
        "dressed": RenderPreset(1440, 850, 8, 9, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw, build_scene=build),
    difficulty_profile=PROFILE,
)
