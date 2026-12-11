"""Rail museum case authoring contract."""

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
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.diagram import diagram
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.layout import (
    FILM_SIZE,
    PRIVATE,
    QUERY,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE

QUESTION = (
    "Track the carrier marked orange. The band comes off before the first pulse. "
    "Images 3–5 follow successive pulses. Per pulse, each carrier stays or moves one "
    "brass stop along the fixed rails. They cannot share a stop or pass each other "
    "on a segment.\n\n"
    "At its final stop, swing the level arm from keyed home only away from the "
    "fitted stop, with the stalk extended. Then telescope toward a pad within the "
    "jig limit. Keep the other arm stowed. Deck squares are 200 mm and jig squares 100 mm. "
    "Which pad centers can it reach without touching the post? Select all that apply."
)

OPTIONS = {letter: f"Pad {letter}" for letter in "ABCD"}


class RailCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                capture.variant == "base" and stage == "dressed"
            ):
                yield capture


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.render import (
        exhibit,
    )

    return exhibit(layout, request, preset)


CASE = RailCase(
    difficulty_profile=PROFILE,
    id="rail_demonstrator",
    title="Rail museum reach demonstrator",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(*FILM_SIZE, 3, 8),
        "realistic": RenderPreset(*FILM_SIZE, 8, 8),
        "dressed": RenderPreset(*FILM_SIZE, 10, 10),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
