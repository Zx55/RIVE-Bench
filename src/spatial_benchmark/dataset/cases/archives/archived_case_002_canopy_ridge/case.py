"""Two complementary source views of the covered garden-centre bay."""

from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.prototype.diagram import (
    draw_text,
)

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.layout import (
    CAMERA,
    CONTROL_VIEWS,
    geometry,
)


def view(identifier: int, camera_id: int, name: str) -> View:
    eye, target = CAMERA[camera_id]
    return View(identifier, name, eye, target, 36 * 1010 / 1280, f"{identifier:02d}")


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.render import (
        canopy,
    )

    return canopy(layout, request, preset)


CASE = CaseDefinition(
    id="canopy_ridge",
    title="Garden-centre canopy ridge",
    question="The canopy’s two flat roof faces meet in one straight ridge. If you project that ridge straight down onto the paving, which lettered pad does it cross?",
    options={letter: f"Pad {letter}" for letter in "ABCD"},
    layout=geometry,
    query="canopy_vertical_projection",
    source_views=(view(1, 1, "West rake"), view(2, 2, "East rake")),
    private_views=tuple(
        view(identifier, camera, state)
        for identifier, (state, camera) in CONTROL_VIEWS.items()
    ),
    presets={
        "prototype": RenderPreset(1024, 656, 8, 4),
        "realistic": RenderPreset(1440, 922, 10, 12),
        "dressed": RenderPreset(1440, 922, 10, 12),
    },
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    supports_extra_clutter=True,
)
