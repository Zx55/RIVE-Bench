"""Public setup and camera roles for entryway mirror visibility."""

from pathlib import Path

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
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.layout import (
    EYE_HEIGHT,
    MAT,
    TILE,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.layout import (
    geometry as geometry,
)

from spatial_benchmark.dataset.cases.case_018_entryway_mirror.prototype.visual import (
    PRESET as PROTOTYPE_PRESET,
    RESOLUTION,
)

from .profile import PROFILE


QUERY = "direct_visibility"

WIDTH, HEIGHT = RESOLUTION

VIEWS = (
    View(1, "01-mirror", (0.45, 2.30, 1.50), (-2.20, 3.40, 1.07), 36, "01-mirror"),
    View(
        2, "02-shoe-bench", (0.08, 1.82, 1.58), (0.17, 3.58, 0.24), 22, "02-shoe-bench"
    ),
    View(
        3,
        "03-inside-door",
        (1.15, 4.05, 1.46),
        (-0.20, 1.21, 0.96),
        17,
        "03-inside-door",
    ),
    View(4, "04-landing", (2.28, -1.90, 1.42), (-0.25, -0.62, 1.02), 16, "04-landing"),
    View(
        5,
        "05-bench-side",
        (-2.16, 4.08, 1.36),
        (-1.44, 3.38, 1.36),
        19,
        "05-bench-side",
    ),
)

QUESTION = (
    "Stand at the center of the striped doormat with your eyes "
    f"{EYE_HEIGHT:.2f} m above the tiled floor ({EYE_HEIGHT / TILE:g} tile widths). "
    "What happens to your direct line of sight to the folded yellow umbrella?"
)
OPTIONS = {
    "A": "The doorway allows a clear line of sight to the umbrella.",
    "B": "The wall beside the doorway blocks the line of sight.",
    "C": "The line of sight passes through the doorway but is blocked by furniture beyond it.",
    "D": "Insufficient evidence",
}


PRESETS = {
    "prototype": PROTOTYPE_PRESET,
    "realistic": RenderPreset(WIDTH, HEIGHT, 32, 16),
    "dressed": RenderPreset(WIDTH, HEIGHT, 32, 16, background_clutter=True),
}
ORACLE = View(
    6,
    "Private view from the mat",
    (*MAT, EYE_HEIGHT),
    (0.04, 1.97, 1.17),
    28,
    "from-mat",
)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_018_entryway_mirror.prototype.diagram import (
        draw_prototype,
    )

    draw_prototype(output)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_018_entryway_mirror.render import (
        open_scene,
    )

    return open_scene(request, preset)


def review_pool(case: CaseDefinition, review: PoolReview) -> PoolAudit:
    from spatial_benchmark.dataset.cases.case_018_entryway_mirror.evidence.review import (
        review_pool as review_entryway,
    )

    return review_entryway(review)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="entryway_mirror",
    title="Entryway mirror and doorway visibility",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=VIEWS,
    private_views=(ORACLE,),
    presets=PRESETS,
    text_stage={"diagram": "entryway_mirror"},
    hooks=CaseHooks(draw_text, build_scene, review_pool),
    root_is_pool=True,
    supports_extra_clutter=True,
    requires_assets=True,
    view_snapshot_keys=("name", "lens_mm"),
)
