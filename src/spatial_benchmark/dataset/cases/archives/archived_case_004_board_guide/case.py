"""Authoring hooks for the serving board guide and its independent tile chart."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.diagram import (
    diagram,
)
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)


class GuideCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.render import (
        counter,
    )

    return counter(layout, request, preset)


CASE = GuideCase(
    id="serving_board_guide",
    title="Serving board alignment guide",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1280, 864, 4, 4),
        "realistic": RenderPreset(1280, 864, 8, 4),
        "dressed": RenderPreset(1280, 864, 12, 4),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
