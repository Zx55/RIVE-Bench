"""Define the available index stations and the isolated omission camera pool."""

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
    CONTROL_ROLES,
    OPTIONS,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class IndexingCase(CaseDefinition):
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
    text = (Path(__file__).parent / "prototype" / "text_prompt.md").read_text()
    (output / "text-prototype.md").write_text(text)


CASE = IndexingCase(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, range(1, 6))),
    private_views=tuple(map(view, CONTROL_ROLES)),
    presets={
        "prototype": RenderPreset(800, 605, 4, 6),
        "dressed": RenderPreset(1250, 890, 8, 8, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw, build_scene=build),
    difficulty_profile=PROFILE,
)
