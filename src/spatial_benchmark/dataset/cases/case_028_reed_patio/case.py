"""Pinhole evidence and verification contract for the reed-screen patio."""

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
from spatial_benchmark.dataset.cases.case_028_reed_patio.diagram import diagram
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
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


class PatioCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_028_reed_patio.render import patio

    return patio(layout, request, preset)


CASE = PatioCase(
    difficulty_profile=PROFILE,
    id="reed_patio",
    title="Reed-screen patio",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 4, 8),
        "realistic": RenderPreset(*SIZE, 8, 8),
        "dressed": RenderPreset(*SIZE, 12, 8),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
