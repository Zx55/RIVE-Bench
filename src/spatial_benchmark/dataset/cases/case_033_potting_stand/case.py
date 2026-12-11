"""Hooks for the potting table and the inverted stand."""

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
from spatial_benchmark.dataset.cases.case_033_potting_stand.diagram import diagram
from spatial_benchmark.dataset.cases.case_033_potting_stand.layout import (
    OPTS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCES,
    geometry,
    view,
)

from .profile import PROFILE


class PottingCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_033_potting_stand.render import make_pool

    return make_pool(layout, request, preset)


CASE = PottingCase(
    difficulty_profile=PROFILE,
    id=QUERY,
    title="The potting stand",
    question=QUESTION,
    options=OPTS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCES)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(920, 720, 4, 6),
        "realistic": RenderPreset(1280, 1000, 10, 6),
        "dressed": RenderPreset(1280, 1000, 14, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
