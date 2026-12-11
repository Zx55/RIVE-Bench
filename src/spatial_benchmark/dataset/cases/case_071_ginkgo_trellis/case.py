"""Registered authoring case for the complementary trellis observations."""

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
    QUERY,
    QUESTION,
    RELEASE,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class TrellisCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build(
    layout: Record,
    request: RenderRequest,
    preset: RenderPreset,
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw_text(_case: CaseDefinition, _layout: Record, root: Path) -> None:
    text = Path(__file__).parent / "prototype" / "text_prompt.md"
    root.mkdir(parents=True, exist_ok=True)
    (root / "text-prototype.md").write_text(text.read_text())


CASE = TrellisCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, RELEASE)),
    private_views=tuple(map(view, CONTROLS)),
    presets={
        "prototype": RenderPreset(1000, 850, 6, 6),
        "realistic": RenderPreset(1180, 1003, 7, 10),
        "dressed": RenderPreset(1180, 1003, 7, 12, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
    difficulty_profile=PROFILE,
)
