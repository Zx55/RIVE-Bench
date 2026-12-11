"""Gallery casing authoring contract."""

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
from spatial_benchmark.dataset.cases.case_031_gallery_casing.diagram import diagram
from spatial_benchmark.dataset.cases.case_031_gallery_casing.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class CasingCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_031_gallery_casing.render import gallery

    return gallery(layout, request, preset)


CASE = CasingCase(
    difficulty_profile=PROFILE,
    id="gallery_casing",
    title="Gallery casing survey",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1400, 790, 4, 8),
        "realistic": RenderPreset(1400, 790, 10, 8),
        "dressed": RenderPreset(1400, 790, 14, 8),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
