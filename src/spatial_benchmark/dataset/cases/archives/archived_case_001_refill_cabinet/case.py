"""Question and authoring hooks for the three refill cabinet originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.layout import (
    geometry,
)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.render import (
        assemble,
    )

    return assemble(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.prototype.diagram import (
        draw_plan,
    )

    draw_plan(case, layout, output)


QUESTION = (
    "Each bay of the cabinet holds one detergent canister. Imagine a line on the floor "
    "starting at the front center of the bay with the blue-capped canister that has a "
    "round loop handle. The line extends straight out, perpendicular to the front of "
    "the cabinet. Which floor marker in Image {floor} would it cross? Choose one."
)

CASE = CaseDefinition(
    id="refill_cabinet",
    title="Refill Cabinet",
    question=QUESTION.format(floor=3),
    question_template={"text": QUESTION, "views": {"floor": 3}},
    options={letter: f"Marker {letter}" for letter in "ABCD"},
    layout=geometry,
    query="aperture_join_floor_ray",
    source_views=(
        View(1, "Upper inspection openings", (0, -4.1, 1.95), (0, 0, 1.64), 35.15625),
        View(2, "Lower access openings", (0, -4.1, 1.03), (0, 0, 0.71), 35.15625),
        View(3, "Floor alignment", (0, -3.65, 2.43), (0, -1, 0), 29.032258),
    ),
    presets={
        "prototype": RenderPreset(680, 197, 4, 8),
        "realistic": RenderPreset(1360, 395, 16, 8),
        "dressed": RenderPreset(1360, 395, 16, 8, background_clutter=True),
    },
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    supports_extra_clutter=True,
)
