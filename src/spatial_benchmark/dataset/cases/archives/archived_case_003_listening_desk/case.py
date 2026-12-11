"""Capture contract for the listening-desk registration and routing case."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.diagram import (
    diagram,
)
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SIZE,
    SOURCE,
    geometry,
    view,
)


class ListeningCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.render import (
        desk,
    )

    return desk(layout, request, preset)


CASE = ListeningCase(
    id="listening_desk",
    title="Listening desk cable tags",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 5, 9),
        "realistic": RenderPreset(*SIZE, 10, 9),
        "dressed": RenderPreset(*SIZE, 14, 9),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
