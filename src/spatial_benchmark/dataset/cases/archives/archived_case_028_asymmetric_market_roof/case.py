"""Authoring definition for the asymmetric market shelter."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CASE_ID, OPTIONS, QUERY, QUESTION, TITLE, geometry, view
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
    source_views=(
        view(1, "roof_section"),
        view(2, "facade"),
        view(4, "rack_heights"),
        view(5, "floor_plan"),
    ),
    private_views=(view(6, "oracle"),),
    presets={
        "prototype": RenderPreset(1050, 600, 5, 4),
        "realistic": RenderPreset(1260, 720, 11, 4),
        "dressed": RenderPreset(1260, 720, 11, 4, background_clutter=True),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    difficulty_profile=PROFILE,
)
