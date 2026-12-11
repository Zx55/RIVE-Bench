"""Authoring hooks for the terraced rainwater court."""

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
from spatial_benchmark.dataset.cases.case_022_rainwater_court.diagram import diagram
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    OPTIONS,
    ORIGINALS,
    PRIVATE,
    QUERY,
    QUESTION,
    SIZE,
    geometry,
    view,
)

from .profile import PROFILE


class RainwaterCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_022_rainwater_court.render import court

    return court(layout, request, preset)


CASE = RainwaterCase(
    difficulty_profile=PROFILE,
    id="rainwater_court",
    title="Terraced rainwater court",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, ORIGINALS)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 3, 8),
        "realistic": RenderPreset(*SIZE, 7, 10),
        "dressed": RenderPreset(*SIZE, 10, 10),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
