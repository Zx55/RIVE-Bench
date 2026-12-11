"""Authoring hooks for the temporary café-square rail."""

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


class CafeSquareCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw_text(_case: CaseDefinition, _layout: Record, root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    setup = Path(__file__).parent / "prototype/text_prompt.md"
    (root / "text-prototype.md").write_text(setup.read_text())


CASE = CafeSquareCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, (1, 2, 3, 4))),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1000, 850, 6, 6),
        "realistic": RenderPreset(1350, 1060, 9, 9),
        "dressed": RenderPreset(1350, 1060, 10, 9, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
    difficulty_profile=PROFILE,
)
