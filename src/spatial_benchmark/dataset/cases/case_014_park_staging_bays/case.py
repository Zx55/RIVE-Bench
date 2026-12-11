"""Public park question and shared authoring hooks."""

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
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.layout import (
    BAY_NAMES,
    CONTROL_IDS,
    ORIGINALS,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The dark drain is a single closed loop on the level court. The complete bronze "
    "inlay runs from the striped threshold to the round survey socket. Both the "
    "striped threshold and the checkered entrance are outside the loop. Which "
    "marked bays are on the same side of the loop as the socket and have enough "
    "overhead clearance for an upright frame whose top is at the height marked by "
    "the yellow post tabs? Select all that apply. One or more may be correct."
)


class ParkCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_014_park_staging_bays.render import park

    return park(layout, request, preset)


CASE = ParkCase(
    difficulty_profile=PROFILE,
    id="park_staging_bays",
    title="Park event staging bays",
    question=QUESTION,
    options={letter: f"{name} bay" for letter, name in BAY_NAMES.items()},
    layout=geometry,
    query="crossing_parity_and_bay_clearance",
    source_views=tuple(map(camera, ORIGINALS)),
    private_views=tuple(map(camera, CONTROL_IDS)),
    presets={
        "prototype": RenderPreset(1120, 701, 4, 12),
        "realistic": RenderPreset(1120, 701, 11, 12),
        "dressed": RenderPreset(1120, 701, 11, 12),
    },
    hooks=CaseHooks(build_scene=build),
    supports_extra_clutter=True,
)
