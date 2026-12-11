"""Author the branch selector and fixed-guide clearance fixture."""

from collections.abc import Iterator
from pathlib import Path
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
from spatial_benchmark.dataset.cases.case_002_service_linkage.layout import (
    CHOICES,
    PRIVATE,
    QUESTION,
    SIZE,
    SOURCE,
    camera,
    geometry,
)

from .profile import PROFILE


class LinkageCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_002_service_linkage.render import linkage

    return linkage(layout, request, preset)


def draw_text(_case: CaseDefinition, layout: Record, target: Path) -> None:
    from spatial_benchmark.dataset.cases.case_002_service_linkage.diagram import draw

    draw(layout, target)


CASE = LinkageCase(
    difficulty_profile=PROFILE,
    id="service_linkage",
    title="Service linkage clearance shoe",
    question=QUESTION,
    options=CHOICES,
    layout=geometry,
    query="fixed_link_branch_sweep",
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 7, 8),
        "realistic": RenderPreset(*SIZE, 11, 12),
        "dressed": RenderPreset(*SIZE, 13, 14),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build),
)
