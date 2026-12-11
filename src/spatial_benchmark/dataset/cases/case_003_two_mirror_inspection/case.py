"""Two-mirror inspection followed by visibility from four low camera mounts."""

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
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.layout import (
    CAMERA,
    COVER_BLUE,
    CHARTS,
    OPTICAL_LENS,
    ORIGINALS,
    ROLES,
    STATIONS,
    decode,
    layout,
)

from .profile import PROFILE

QUESTION = (
    "The inspection hood's level central sightline follows its brass guide from "
    "above the round fastener. The notches mark the image center and the horizontal "
    "field is about 10°. Each Brass or Blue mirror is flat and vertical. Its face "
    "is directly above the light centerline of its labeled shoe. All survey marks "
    "use one paving grid.\n\n"
    "The red disk hangs directly below its track’s light center seam. Place a peg "
    "directly below the disk’s center. Its tip is level with the lenses on the "
    "lettered mounts and below the screen tops. From which mounts could a camera "
    "see the tip directly through a gap in its screen? Select all that apply. One "
    "or more may be correct."
)


def view(identifier: int) -> View:
    role, _, cover = decode(identifier, "base")
    name = ROLES[role - 1] if identifier == role else f"{ROLES[role - 1]} {identifier}"
    if cover:
        name = f"{cover} opaque intervention"
    if role == 1:
        return View(
            identifier,
            name,
            tuple(v / 1000 for v in CAMERA),
            (2.0, 0.24, 1.8),
            OPTICAL_LENS,
        )
    ch = CHARTS[role]
    x, y = (v / 1000 for v in ch.center)
    return View(identifier, name, (x, y, ch.height_mm / 1000), (x, y, 0.0), 50.0)


def build_scene(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.render import (
        inspection_suite,
    )

    return inspection_suite(config, request, preset)


class InspectionCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


CASE = InspectionCase(
    difficulty_profile=PROFILE,
    id="two_mirror_inspection",
    title="Two-mirror inspection suite",
    question=QUESTION,
    options={station: f"Mount {station}" for station in STATIONS},
    layout=layout,
    query="ordered_finite_mirror_returns_then_low_screen_sightlines",
    source_views=tuple(map(view, ORIGINALS)),
    private_views=tuple(map(view, range(7, COVER_BLUE + 1))),
    presets={
        "prototype": RenderPreset(1100, 740, 4, 9),
        "realistic": RenderPreset(1100, 740, 8, 9),
        "dressed": RenderPreset(1100, 740, 10, 9),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
