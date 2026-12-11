"""Shared benchmark capture hooks for the river boardwalk."""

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


class RiverBoardwalkCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw_text(_case: CaseDefinition, _layout: Record, root: Path) -> None:
    description = Path(__file__).parent / "prototype" / "text_prompt.md"
    root.mkdir(parents=True, exist_ok=True)
    (root / "text-prototype.md").write_text(description.read_text())


CASE = RiverBoardwalkCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, (1, 2, 3, 4))),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(900, 800, 5, 6),
        "realistic": RenderPreset(1300, 970, 8, 10),
        "dressed": RenderPreset(1370, 1050, 9, 10, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=assemble),
    difficulty_profile=PROFILE,
)
