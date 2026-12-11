"""Case definition for the library storage bench."""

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
    output.mkdir(parents=True, exist_ok=True)
    text = Path(__file__).with_name("prototype") / "text_prompt.md"
    (output / f"{case.id}.md").write_text(text.read_text())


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
        view(1, "front"),
        view(2, "cabinet"),
        view(3, "rear"),
        view(4, "end"),
    ),
    private_views=(view(5, "oracle"),),
    presets={
        "prototype": RenderPreset(740, 510, 5, 4),
        "realistic": RenderPreset(1056, 736, 18, 4),
        "dressed": RenderPreset(1056, 736, 18, 4, background_clutter=True),
    },
    supports_extra_clutter=True,
    difficulty_profile=PROFILE,
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
)
