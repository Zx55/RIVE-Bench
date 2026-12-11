"""Authoring registration for the bicycle-court signs."""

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
    QUERY,
    QUESTION,
    TITLE,
    camera_view,
    geometry,
)
from .profile import PROFILE


class BicycleCourtCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


def draw(_case: CaseDefinition, _layout: Record, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "text-prototype.md").write_text(
        (Path(__file__).parent / "prototype/text_prompt.md").read_text()
    )


CASE = BicycleCourtCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(camera_view, (1, 2, 3, 4))),
    private_views=tuple(map(camera_view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1000, 840, 6, 7),
        "realistic": RenderPreset(1220, 880, 10, 9),
        "dressed": RenderPreset(1350, 880, 12, 9, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw, build_scene=build),
)
