"""Public geometry question and stage hooks for case 046."""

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
from spatial_benchmark.dataset.cases.case_032_planter_dip.diagram import diagram
from spatial_benchmark.dataset.cases.case_032_planter_dip.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class PlanterDip(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_032_planter_dip.render import make_pool

    return make_pool(layout, request, preset)


CASE = PlanterDip(
    difficulty_profile=PROFILE,
    id=QUERY,
    title="Planter-base dip test",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1440, 1000, 4, 4),
        "realistic": RenderPreset(1440, 1000, 12, 4),
        "dressed": RenderPreset(1440, 1000, 12, 4),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
