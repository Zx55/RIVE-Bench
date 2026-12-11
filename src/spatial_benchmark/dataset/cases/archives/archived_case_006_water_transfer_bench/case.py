"""Public question and scoped build hook for the water-transfer bench."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.layout import (
    CAPTURES,
    COLORS,
    ORIGINALS,
    SIZE,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The tanks are vented and contain the same still water. The hose joins its two "
    "sockets and the capped socket is sealed. The two rack bars mark the same "
    "elevations across views. Which receiver outlet is highest among those fully "
    "below its waterline? Each opening lies within the rim of its colored cap. "
    "Choose one."
)


class WaterBenchCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.render import (
        water_bench,
    )

    return water_bench(layout, request, preset)


CASE = WaterBenchCase(
    difficulty_profile=PROFILE,
    id="water_transfer_bench",
    title="Water-transfer bench",
    question=QUESTION,
    options=COLORS,
    layout=geometry,
    query="highest_submerged_outlet_from_connected_height",
    source_views=tuple(map(camera, ORIGINALS)),
    private_views=tuple(map(camera, sorted(set(CAPTURES) - set(ORIGINALS)))),
    presets={
        "prototype": RenderPreset(*SIZE, 6, 10),
        "realistic": RenderPreset(*SIZE, 16, 10),
        "dressed": RenderPreset(*SIZE, 24, 10),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
