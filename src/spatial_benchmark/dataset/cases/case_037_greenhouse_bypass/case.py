"""Question and camera pool for the greenhouse service bypass."""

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
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.layout import geometry

from .profile import PROFILE

CAMERAS = (
    ((1.24, -0.86, 0.56), -9, 39, 280),
    ((6.74, 0.24, 0.60), -4, 39, 235),
    ((3.85, -0.13, 0.63), 14, 24, 275),
    ((6.44, 4.18, 0.49), 4, 38, 226),
    ((10.42, 4.62, 0.50), 21, 24, 211),
)


def view(view_id: int, name: str) -> View:
    center, yaw, pitch, scale = CAMERAS[view_id - 1]
    heading, angle = radians(yaw), radians(pitch)
    standoff = 15.0
    offset = (
        sin(heading) * cos(angle) * standoff,
        -cos(heading) * cos(angle) * standoff,
        sin(angle) * standoff,
    )
    eye = tuple(at + delta for at, delta in zip(center, offset, strict=True))
    return View(view_id, name, eye, center, 36 * standoff * scale / 1000)


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.render import (
        greenhouse,
    )

    return greenhouse(layout, request, preset)


def draw_text(case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.prototype.diagram import (
        draw_plan,
    )

    draw_plan(case, layout, output)


CASE = CaseDefinition(
    difficulty_profile=PROFILE,
    id="greenhouse_bypass",
    title="Greenhouse Service Bypass",
    question=(
        "All pictured pipes and fittings are open, and spans between fittings are "
        "continuous and unbranched. Remove the pipe section tagged SERVICE and cap "
        "the two exposed pipe ends. Which labeled bench feeds still have an open "
        "path from IN? Select all that apply. One or more may be correct."
    ),
    options={"A": "BASIL", "B": "CHIVES", "C": "SAGE", "D": "MINT"},
    layout=geometry,
    query="post_spool_removal_reachability",
    source_views=tuple(
        view(i, name)
        for i, name in enumerate(
            (
                "Service corner",
                "Lower east crossing",
                "Lower west crossing",
                "Upper west crossing",
                "Upper east crossing",
            ),
            start=1,
        )
    ),
    presets={
        "prototype": RenderPreset(800, 576, 6, 6),
        "realistic": RenderPreset(1150, 828, 18, 8),
        "dressed": RenderPreset(1150, 828, 18, 8, background_clutter=True),
    },
    hooks=CaseHooks(draw_text=draw_text, build_scene=build_scene),
    supports_extra_clutter=True,
)
