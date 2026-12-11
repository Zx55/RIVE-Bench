"""Native text, prototype, and photographed shade service stages."""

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

from .diagram import draw
from .layout import (
    CASE_ID,
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    QUESTION,
    TITLE,
    geometry,
    view,
)
from .profile import PROFILE


class AwningChains(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if capture.variant == "base" or not capture.private:
                yield capture


def render(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(plan, request, preset)


CASE = AwningChains(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    query=QUERY,
    layout=geometry,
    source_views=tuple(map(view, PUBLIC)),
    private_views=tuple(map(view, CONTROLS)),
    hooks=CaseHooks(draw_text=draw, build_scene=render),
    presets={
        "prototype": RenderPreset(1014, 744, 5, 6),
        "realistic": RenderPreset(1420, 1042, 7, 6),
        "dressed": RenderPreset(1420, 1042, 8, 6, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
)
