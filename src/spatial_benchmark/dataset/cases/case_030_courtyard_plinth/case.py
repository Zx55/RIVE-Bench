"""Public item, render stages, and local hooks for the courtyard plinth."""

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
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.layout import (
    ORIGINALS,
    SHADE,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "If the plinth stood on its four old foot impressions again, which ball's "
    "center would it hide from an eye directly above the round black socket's "
    "center at ball-center height? The courtyard is level and the plinth's opaque "
    "sides rise vertically from the underside's perimeter above that height. Choose "
    "one."
)


class CourtyardCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.render import (
        courtyard,
    )

    return courtyard(layout, request, preset)


CASE = CourtyardCase(
    difficulty_profile=PROFILE,
    id="courtyard_plinth",
    title="Courtyard plinth sightline",
    question=QUESTION,
    options={
        letter: f"{color.capitalize()} ball"
        for letter, color in zip("ABCD", SHADE, strict=True)
    },
    layout=geometry,
    query="former_plinth_sightline",
    source_views=tuple(map(camera, ORIGINALS)),
    private_views=tuple(camera(10 * k + i) for k in ORIGINALS for i in ORIGINALS),
    presets={
        "prototype": RenderPreset(1100, 850, 5, 9),
        "realistic": RenderPreset(1100, 850, 13, 9),
        "dressed": RenderPreset(1100, 850, 20, 9),
    },
    hooks=CaseHooks(build_scene=build),
    supports_extra_clutter=True,
)
