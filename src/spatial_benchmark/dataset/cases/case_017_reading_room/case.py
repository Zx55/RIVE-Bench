"""The four-role reading-room arrangement and its capture hooks."""

from collections.abc import Iterator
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
from spatial_benchmark.dataset.cases.case_017_reading_room.diagram import diagram
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SIZE,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class ReadingRoomCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_017_reading_room.render import room

    return room(layout, request, preset)


CASE = ReadingRoomCase(
    difficulty_profile=PROFILE,
    id="reading_room_chests",
    title="Reading-room storage chests",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 4, 8),
        "realistic": RenderPreset(*SIZE, 9, 10),
        "dressed": RenderPreset(*SIZE, 13, 12),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
