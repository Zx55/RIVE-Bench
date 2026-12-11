"""Question and shared-builder hooks for the arcade tile."""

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
from spatial_benchmark.dataset.cases.case_016_arcade_tile.layout import (
    CONTROLS,
    GEOMETRY,
    SIZE,
    SOURCES,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "Seat the bronze tile face up in the square recess. Both ears must fit the edge "
    "pockets and the post must pass through one hole. The protective board is "
    "centered on the recess with parallel edges. Which ceramic disk lies on the ray "
    "from the seated tile's center along its arrow? Choose one."
)


class ArcadeCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_016_arcade_tile.render import arcade

    return arcade(layout, request, preset)


CASE = ArcadeCase(
    difficulty_profile=PROFILE,
    id="arcade_tile",
    title="Arcade direction tile",
    question=QUESTION,
    options={letter: f"{color} disk" for letter, color in GEOMETRY["colors"].items()},
    layout=geometry,
    query="mated_tile_arrow_disk",
    source_views=tuple(map(camera, SOURCES)),
    private_views=tuple(map(camera, CONTROLS)),
    presets={
        "prototype": RenderPreset(*SIZE, 5, 10),
        "realistic": RenderPreset(*SIZE, 14, 10),
        "dressed": RenderPreset(*SIZE, 18, 10),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(build_scene=build),
)
