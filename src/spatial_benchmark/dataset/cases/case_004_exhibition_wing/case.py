"""Case contract for the exhibition-wing lamp and four observer frames."""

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
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.diagram import diagram
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    SOURCE,
    geometry,
    view,
)

from .profile import PROFILE


class ExhibitionCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for entry in super().captures(stage):
            if not entry.private or (stage == "dressed" and entry.variant == "base"):
                yield entry


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_004_exhibition_wing.render import (
        exhibition,
    )

    return exhibition(layout, request, preset)


CASE = ExhibitionCase(
    difficulty_profile=PROFILE,
    id="exhibition_wing_lamp",
    title="Exhibition-wing lamp",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(view, SOURCE)),
    private_views=tuple(map(view, PRIVATE)),
    presets={
        "prototype": RenderPreset(1600, 1200, 3, 5),
        "realistic": RenderPreset(1600, 1200, 6, 5),
        "dressed": RenderPreset(1600, 1200, 8, 5, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
