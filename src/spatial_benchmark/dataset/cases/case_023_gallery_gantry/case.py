"""Public question and shared authoring hooks for the gallery gantry."""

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
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.layout import (
    CAPTURES,
    SOURCE,
    WIDTH,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The striped head is a rigid attachment on one of the two carriages. Each "
    "carriage only slides along its rail, and the head's arm keeps its shape and "
    "orientation. The final stops are shown in Image 3. The head's connector is "
    "directly below the orange stripe in Image 4 and at the same height as the sockets. "
    "Use the straight distance between connector centers in that horizontal plane. The "
    "blue lead is as long as the distance between its two brass peg centers. At the "
    "final stops, which sockets can that lead connect to the head, one at a time? "
    "Treat the connectors as points and allow a clear straight run with slack. "
    "Select all that apply. One or more may be correct."
)


class GantryCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_023_gallery_gantry.render import (
        make_gantry,
    )

    return make_gantry(layout, request, preset)


CASE = GantryCase(
    difficulty_profile=PROFILE,
    id="gallery_gantry",
    title="Gallery gantry test lead",
    question=QUESTION,
    options={
        "A": "Red socket A",
        "B": "Green socket B",
        "C": "Amber socket C",
        "D": "Blue socket D",
    },
    layout=geometry,
    query="rigid_comotion_and_lead_reach",
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, sorted(set(CAPTURES) - set(SOURCE)))),
    presets={
        "prototype": RenderPreset(WIDTH, 535, 5, 9),
        "realistic": RenderPreset(WIDTH, 535, 10, 9),
        "dressed": RenderPreset(WIDTH, 535, 14, 9),
    },
    hooks=CaseHooks(build_scene=build),
    supports_extra_clutter=True,
)
