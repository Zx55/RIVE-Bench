"""Authoring hooks for the spring-mounted parts bench sweeper."""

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

from .diagram import diagram
from .layout import OPTIONS, PRIVATE, QUERY, QUESTION, SOURCES, geometry, view


class SweeperCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_005_bench_sweeper.render import (
        make_pool,
    )

    return make_pool(layout, request, preset)


CASE = SweeperCase(
    id=QUERY,
    title="Parts-bench sweeper",
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, SOURCES)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(920, 620, 4, 6),
        "realistic": RenderPreset(1536, 1018, 10, 6),
        "dressed": RenderPreset(1536, 1018, 14, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
