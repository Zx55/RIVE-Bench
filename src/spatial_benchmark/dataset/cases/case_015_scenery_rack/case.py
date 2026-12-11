"""Three original images identify a socket-line direction on a scenery rack."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_015_scenery_rack.layout import (
    CAPTURE_NAMES,
    CONTROLS,
    LETTERS,
    camera,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "The fronts of the flats face the audience at the wooden stage edge. The flats "
    "occupy distinct neighboring tracks, and the red and blue socket centers are "
    "two track spacings apart across the stage. In the overhead view, which marked "
    "strip is closest to parallel to the line joining those centers? Choose one."
)


def view(identifier: int) -> View:
    eye, target, lens, _ = camera(identifier)
    return View(identifier, CAPTURE_NAMES[identifier], eye, target, lens)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_015_scenery_rack.render import (
        scenery_rack,
    )

    return scenery_rack(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="scenery_rack",
    title="Scenery rack",
    question=QUESTION,
    options={letter: f"Strip {letter}" for letter in LETTERS},
    layout=geometry,
    query="scenery_socket_plan_direction",
    source_views=tuple(map(view, (1, 2, 3))),
    private_views=tuple(map(view, CONTROLS)),
    presets={
        "prototype": RenderPreset(1100, 720, 4, 6),
        "realistic": RenderPreset(1100, 720, 12, 6),
        "dressed": RenderPreset(1100, 720, 12, 6),
    },
    hooks=CaseHooks(build_scene=build_scene),
    supports_extra_clutter=True,
)
