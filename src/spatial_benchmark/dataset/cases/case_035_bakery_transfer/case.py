"""Public wording and authoring hooks for the bakery transfer cabinet."""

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
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.diagram import draw_deck
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    OPTIONS,
    PRIVATE,
    QUESTION,
    SIZE,
    SOURCE,
    camera,
    geometry,
)

from .profile import PROFILE


class BakeryCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_035_bakery_transfer.render import bakery

    return bakery(layout, request, preset)


CASE = BakeryCase(
    difficulty_profile=PROFILE,
    id="bakery_transfer",
    title="Bakery transfer cabinet",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query="order_bound_gate_drop",
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 6, 9),
        "realistic": RenderPreset(*SIZE, 14, 9),
        "dressed": RenderPreset(*SIZE, 20, 9),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_deck, build_scene=build),
)
