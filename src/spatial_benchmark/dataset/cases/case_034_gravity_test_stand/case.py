"""Transport an occluded feeder sleeve into a gravity-guided station query."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.layout import (
    CONTROLS,
    GEOMETRY,
    PREP_X,
    PROFILE_WIDTH,
    geometry,
)

from .profile import PROFILE

VIEW_NAMES = ("Open feeder", "Docked feeder", "Guide lanes", "Receivers")


def view(identifier: int, photograph: int, name: str) -> View:
    camera = GEOMETRY["cameras"][photograph - 1]
    x = PREP_X if photograph == 1 else 0
    eye, target = (
        (point[0] + x, point[1], point[2])
        for point in (camera["eye"], camera["target"])
    )
    return View(identifier, name, eye, target, 36 * camera["focal_px"] / PROFILE_WIDTH)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.render import (
        gravity,
    )

    return gravity(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.prototype.diagram import (
        draw_plan,
    )

    draw_plan(case, layout, output)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="gravity_test_stand",
    title="Gravity test stand",
    question=(
        "The red drop sleeve stays fixed to the feeder as it is covered and moved. "
        "A ball released through it falls vertically to the deck and rolls downhill "
        "in the lane it lands in. With the feeder on the test stand, which cup "
        "catches the ball? Choose one."
    ),
    options={letter: f"Cup {letter}" for letter in "ABCD"},
    query="gravity_guide_destination",
    layout=geometry,
    source_views=tuple(
        view(index, index, name) for index, name in enumerate(VIEW_NAMES, 1)
    ),
    private_views=tuple(
        view(identifier, photo, f"{title} · {VIEW_NAMES[photo - 1]}")
        for identifier, (title, photo) in CONTROLS.items()
    ),
    presets={
        "prototype": RenderPreset(960, 540, 6, 8),
        "realistic": RenderPreset(1280, 720, 12, 10),
        "dressed": RenderPreset(1280, 720, 12, 10),
    },
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    supports_extra_clutter=True,
)
