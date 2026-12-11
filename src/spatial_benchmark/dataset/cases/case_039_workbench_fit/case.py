"""Public question, camera roles, and selected originals for workbench clearance."""

from pathlib import Path
from string import ascii_uppercase

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    PoolAudit,
    PoolReview,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_039_workbench_fit import layout

from .profile import PROFILE

QUERY = "box_clearance"


def scene_geometry() -> Record:
    return {"base": layout.geometry(False), "twin": layout.geometry(True)}


def draw_text(case: CaseDefinition, geometry: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_039_workbench_fit.prototype.text import (
        draw_text as draw_workbench,
    )

    draw_workbench(case, geometry, output)


def build_scene(
    geometry: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_039_workbench_fit.render import open_scene

    return open_scene(request)


def review_pool(case: CaseDefinition, review: PoolReview) -> PoolAudit:
    from spatial_benchmark.dataset.cases.case_039_workbench_fit.review import (
        review_pool as review_workbench,
    )

    return review_workbench(case, review)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="fit",
    title="Storage bin under a workbench",
    question="The bin and workbench are on the same square-tiled floor. "
    "Keep the bin's handle facing out and leave the orange stop spanning the bay in place. "
    "Which statement about placing the entire bin under the workbench, behind its front edge, is correct?",
    options=dict(
        zip(
            ascii_uppercase[:4],
            (
                "The bin fits completely under the workbench.",
                "There is enough width and height, but the stop leaves too little depth.",
                "The opening is too narrow for the bin.",
                "The opening is too low for the bin.",
            ),
            strict=True,
        )
    ),
    layout=scene_geometry,
    query=QUERY,
    source_views=(
        View(1, "Bin on the tiled floor", (1.64, -1.66, 1.72), (1.08, -0.89, 0.25), 38),
        View(2, "Front opening", (0.08, -0.70, 2.29), (0.0, 0.17, 0.43), 37),
        View(
            3, "Bench front edge and stop", (2.59, -0.55, 1.04), (0.07, 0.39, 0.34), 34
        ),
        View(
            layout.SIDE_VIEW,
            "Bin and bay side profiles",
            (2.62, 0.14, 0.63),
            (0, 0.14, 0.63),
            35,
        ),
    ),
    private_views=(
        View(
            4,
            "Trial placement at the stop",
            (1.68, -0.61, 0.49),
            (0.0, 0.40, 0.30),
            32,
            "oracle",
        ),
    ),
    text_stage={
        "evidence": (
            "The bin lid and handle on the floor grid",
            "The entrance width between front legs",
            "Common-scale side silhouettes and the stop",
        )
    },
    hooks=CaseHooks(draw_text, build_scene, review_pool),
    supports_samples=False,
    supports_extra_clutter=True,
    view_snapshot_keys=("title", "lens"),
    option_key="choices",
)
