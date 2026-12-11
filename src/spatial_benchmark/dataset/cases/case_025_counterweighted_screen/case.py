"""The five-original counterweighted workshop screen item."""

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.layout import (
    CONTROLS,
    LAYOUT,
    OPTIONS,
    ORACLE,
    SOURCES,
    camera,
    capture_id,
    geometry,
)

from .profile import PROFILE

QUESTION = (
    "Image 1 shows the cord route at a service position. Images 2 and 3 show "
    "the same first stop. The taut fixed-length "
    "cord runs from the plate over the fixed corner pulley, "
    "then either ends at the yellow slide or loops back from its pulley to the "
    "frame clamp. All horizontal runs are parallel to the rail, and the route stays "
    "unchanged. The plate moves vertically without turning, and both datum scales "
    "have the same hole spacing. At the second stop (Image 5), which keeper hole is "
    "covered completely from behind, blocking a pin pushed through it "
    "perpendicularly? Choose one."
)


def view(identifier: int) -> View:
    eye, target, lens, _ = camera(identifier)
    control, original = capture_id(identifier)
    name = (
        "Second stop with cage open"
        if identifier == ORACLE
        else LAYOUT["views"][original - 1]["label"]
    )
    if control:
        name = f"Control {control} / {name}"
    return View(identifier, name, eye, target, lens)


def build(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.render import (
        workshop,
    )

    return workshop(layout, request, preset)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="counterweighted_screen",
    title="Counterweighted workshop screen",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query="keeper_obstruction_after_cord_travel",
    source_views=tuple(map(view, SOURCES)),
    private_views=tuple(map(view, (*CONTROLS, ORACLE))),
    presets={
        "prototype": RenderPreset(980, 620, 3, 6),
        "realistic": RenderPreset(980, 620, 12, 6),
        "dressed": RenderPreset(980, 620, 14, 6),
    },
    hooks=CaseHooks(build_scene=build),
    supports_extra_clutter=True,
)
