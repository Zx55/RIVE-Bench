"""Source packet and render settings for the hoist survey."""

from math import cos, radians, sin
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.layout import (
    UNIT_M,
    VIEWS,
    geometry,
)

from .profile import PROFILE

DISTANCE = 4.55


def view(view_id: int, name: str) -> View:
    (x0, y0, x1, y1), (up_x, up_y), degrees, filename = VIEWS[view_id]
    x, y = (x0 + x1) * UNIT_M / 2, (y0 + y1) * UNIT_M / 2
    angle = radians(degrees)
    width_m = (abs(up_x) * (y1 - y0) + abs(up_y) * (x1 - x0)) * UNIT_M
    eye = (
        x - up_x * DISTANCE * sin(angle),
        y - up_y * DISTANCE * sin(angle),
        DISTANCE * cos(angle),
    )
    return View(view_id, name, eye, (x, y, 0), 36 * DISTANCE / width_m, filename)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_009_hoist_transfer.render import hoist

    return hoist(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_009_hoist_transfer.prototype.diagram import (
        draw_plan,
    )

    draw_plan(case, layout, output)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="hoist_transfer",
    title="Hoist Transfer Sweep",
    question=(
        "The hoist turns about a fixed vertical axis. Its trolley is locked at the "
        "same radius in the survey shots, and the red laser spot is directly below "
        "the hook. In the test the hook can slide from the axis out to that radius. "
        "Turn the boom counterclockwise as seen from above, from the ray through "
        "the START disc's center to the ray through the STOP disc's center. Which "
        "pad centers can the hook reach directly above during the turn? Select all "
        "that apply. One or more may be correct."
    ),
    options={
        "A": "The center of load pad A in Image 5.",
        "B": "The center of load pad B in Image 5.",
        "C": "The center of load pad C in Image 6.",
        "D": "The center of load pad D in Image 6.",
    },
    layout=geometry,
    query="hoist_sector_reach",
    source_views=tuple(
        view(i, name)
        for i, name in enumerate(
            (
                "Survey stop one",
                "Survey stop two",
                "Survey stop three",
                "Control apron",
                "South landing",
                "East landing",
            ),
            start=1,
        )
    ),
    presets={
        "prototype": RenderPreset(910, 620, 6, 6),
        "realistic": RenderPreset(1450, 960, 16, 8),
        "dressed": RenderPreset(1450, 960, 16, 8),
    },
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    supports_extra_clutter=True,
)
