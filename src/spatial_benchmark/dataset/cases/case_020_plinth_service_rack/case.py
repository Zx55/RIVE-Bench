"""Question and stage hooks for the plinth service rack."""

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
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import (
    CONTROLS,
    FILM,
    SOURCES,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "Which gauge seats on the floor shoe connected to the tray by a continuous "
    "chain of flush contacts? A backed-off pad leaves a gap. The rack stays fixed, "
    "and each shoe's pattern is repeated on its inspection plate. Align the gauge's "
    "two locating squares and arrow before lowering it straight down. The round "
    "heads mark two straight pins of equal diameter. They must enter separate "
    "sockets. Socket depth and the rest of the gauge leave clearance. Choose one."
)


class RackCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.render import rack

    return rack(layout, request, preset)


CASE = RackCase(
    difficulty_profile=PROFILE,
    id="plinth_service_rack",
    title="Plinth service rack",
    question=QUESTION,
    options={letter: f"Gauge {letter}" for letter in "ABCD"},
    layout=geometry,
    query="seated_chain_gauge",
    source_views=tuple(map(camera, SOURCES)),
    private_views=tuple(map(camera, CONTROLS)),
    presets={
        "prototype": RenderPreset(*FILM[1].size, 4, 6),
        "realistic": RenderPreset(*FILM[1].size, 12, 6),
        "dressed": RenderPreset(*FILM[1].size, 14, 6),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(build_scene=build),
)
