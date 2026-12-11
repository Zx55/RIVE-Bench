"""Public question and local build hooks for the sign handling tray."""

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
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.layout import (
    CAPTURES,
    ORIGINALS,
    SIZE,
    LAYOUT,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The same rigid sign hangs freely at rest from a different hole in each hanging "
    "view. The plumb cord hangs from the active hole, just in front of and parallel "
    "to the sign face. Each numbered pair of sockets defines a rail centerline. "
    "Hold the sign level above its pictured position in the level tray without "
    "turning it. For which pairs of rails does the vertical line through the sign’s "
    "center of mass meet the tray strictly between their centerlines? Select all "
    "that apply. One or more may be correct."
)


class SignHandlingCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.render import (
        handling_tray,
    )

    return handling_tray(layout, request, preset)


CASE = SignHandlingCase(
    difficulty_profile=PROFILE,
    id="sign_handling_tray",
    title="Mill sign handling tray",
    question=QUESTION,
    options={
        letter: f"Rails {first} and {second}"
        for letter, (first, second) in LAYOUT["tray"]["options"].items()
    },
    layout=geometry,
    query="free_suspension_tray_rail_bracketing",
    source_views=tuple(map(camera, ORIGINALS)),
    private_views=tuple(map(camera, sorted(set(CAPTURES) - set(ORIGINALS)))),
    presets={
        "prototype": RenderPreset(*SIZE, 5, 10),
        "realistic": RenderPreset(*SIZE, 14, 10),
        "dressed": RenderPreset(*SIZE, 20, 10),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
