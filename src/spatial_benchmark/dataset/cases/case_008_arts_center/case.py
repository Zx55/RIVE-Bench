"""Terrace and sill authoring contract."""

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
from spatial_benchmark.dataset.cases.case_008_arts_center.diagram import diagram
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class ArtsCenterCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_008_arts_center.render import arts_center

    return arts_center(layout, request, preset)


CASE = ArtsCenterCase(
    difficulty_profile=PROFILE,
    id="arts_center_terrace",
    title="Terrace elevation at the arts center",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1450, 1010, 3, 6),
        "realistic": RenderPreset(1450, 1010, 8, 6),
        "dressed": RenderPreset(1450, 1010, 10, 6),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
