"""Authoring hooks for the patio cord and its independent tile chart."""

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
from spatial_benchmark.dataset.cases.case_038_patio_cord.diagram import diagram
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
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


class CordCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_038_patio_cord.render import patio

    return patio(layout, request, preset)


CASE = CordCase(
    difficulty_profile=PROFILE,
    id="patio_decoration_cord",
    title="Patio decoration cord",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 3, 8),
        "realistic": RenderPreset(*SIZE, 5, 8),
        "dressed": RenderPreset(*SIZE, 8, 8),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
