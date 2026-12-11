"""Authoring hooks for four calibrated park spillway observations."""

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
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SIZE,
    SOURCE,
    scene_layout,
    view,
)

from .profile import PROFILE


class SpillwayCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.render import (
        spillway,
    )

    return spillway(layout, request, preset)


def draw(case: CaseDefinition, layout: Record, out: Path) -> None:
    from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.diagram import (
        plan,
    )

    plan(case, layout, out)


CASE = SpillwayCase(
    difficulty_profile=PROFILE,
    id="rain_garden_spillway",
    title="Rain-garden spillway",
    question=QUESTION,
    options=OPTIONS,
    layout=scene_layout,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 4, 5),
        "realistic": RenderPreset(*SIZE, 6, 5),
        "dressed": RenderPreset(*SIZE, 8, 5),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw, build_scene=assemble),
)
