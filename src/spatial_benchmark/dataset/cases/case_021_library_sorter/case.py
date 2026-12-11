"""Public wording and build hooks for the library sorter."""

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
from spatial_benchmark.dataset.cases.case_021_library_sorter.layout import (
    CAPTURES,
    COLORS,
    SIZE,
    SOURCE,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "One locked carriage stays at the same stop throughout. Its fixed turquoise tab "
    "hangs in front of that stop's interior backplate. Each stop's exterior cap and "
    "interior backplate have the same number of cuts. Drop a token directly below "
    "the tab on the front-to-back middle line of the tray mouths. The vertical drop "
    "channel is clear. Which tray receives the token? Choose one."
)


class SorterCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_021_library_sorter.render import (
        sorter_scene,
    )

    return sorter_scene(layout, request, preset)


CASE = SorterCase(
    difficulty_profile=PROFILE,
    id="library_sorter",
    title="Library sorter service slot",
    question=QUESTION,
    options=COLORS,
    layout=geometry,
    query="occluded_detent_vertical_tray",
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, sorted(set(CAPTURES) - set(SOURCE)))),
    presets={
        "prototype": RenderPreset(*SIZE, 5, 9),
        "realistic": RenderPreset(*SIZE, 11, 9),
        "dressed": RenderPreset(*SIZE, 15, 9),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(build_scene=build),
)
