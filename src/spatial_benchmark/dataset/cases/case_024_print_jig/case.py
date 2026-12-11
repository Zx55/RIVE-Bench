"""Bind ordinary build hooks to the press photographs."""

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
from spatial_benchmark.dataset.cases.case_024_print_jig.diagram import diagram
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class PrintJig(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_024_print_jig.render import workshop

    return workshop(layout, request, preset)


CASE = PrintJig(
    difficulty_profile=PROFILE,
    id=QUERY,
    title="Hand-cranked print registration jig",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1400, 1050, 3, 4),
        "realistic": RenderPreset(1400, 1050, 7, 4),
        "dressed": RenderPreset(1400, 1050, 10, 4),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
