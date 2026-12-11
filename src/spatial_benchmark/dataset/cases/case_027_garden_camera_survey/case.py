"""Public question and build hooks for the garden camera survey."""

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
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.diagram import (
    draw_garden,
)
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.layout import (
    OPTIONS,
    PRIVATE,
    QUESTION,
    SIZE,
    SOURCE,
    camera,
    geometry,
)

from .profile import PROFILE


class GardenCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.render import (
        garden,
    )

    return garden(layout, request, preset)


CASE = GardenCase(
    difficulty_profile=PROFILE,
    id="garden_camera_survey",
    title="Community garden camera survey",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query="rim_corner_visibility_through_one_aperture",
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, PRIVATE)),
    presets={
        "prototype": RenderPreset(*SIZE, 6, 7),
        "realistic": RenderPreset(*SIZE, 12, 7),
        "dressed": RenderPreset(*SIZE, 16, 7),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_garden, build_scene=build),
)
