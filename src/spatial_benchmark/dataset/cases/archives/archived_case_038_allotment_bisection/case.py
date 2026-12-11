"""Authoring definition for the allotment area division."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, VIEWS, geometry, view
from .profile import PROFILE


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    source = Path(__file__).with_name("prototype") / "text_prompt.md"
    output.mkdir(parents=True, exist_ok=True)
    (output / f"{case.id}.md").write_text(source.read_text())


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from .render import session

    return session(layout, request, preset)


CASE = CaseDefinition(
    id=CASE_ID,
    title=TITLE,
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(view(index, role) for index, role in enumerate(VIEWS[:-1], 1)),
    private_views=(view(5, "oracle"),),
    presets={
        "prototype": RenderPreset(1050, 1272, 7, 3),
        "realistic": RenderPreset(1180, 1430, 13, 4),
        "dressed": RenderPreset(1180, 1430, 13, 4, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    difficulty_profile=PROFILE,
)
