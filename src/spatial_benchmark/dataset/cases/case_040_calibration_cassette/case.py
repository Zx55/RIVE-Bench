"""Staged cassette definition using the shared Blender capture driver."""

from collections.abc import Iterator
from dataclasses import replace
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

from .diagram import diagram
from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, geometry, private_ids, view
from .profile import PROFILE


class CassetteCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or capture.variant == "base":
                yield capture


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = CassetteCase(
    id=CASE_ID,
    title="Calibration cassette",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(view(role) for role in (1, 2, 3, 4, 5, 6)),
    presets={
        "prototype": RenderPreset(900, 740, 6, 8),
        "realistic": RenderPreset(1536, 1260, 12, 10),
        "dressed": RenderPreset(1536, 1260, 14, 10, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=diagram, build_scene=build_scene),
)


def case_with_controls(full: bool) -> CassetteCase:
    return replace(CASE, private_views=tuple(view(i) for i in private_ids(full)))
