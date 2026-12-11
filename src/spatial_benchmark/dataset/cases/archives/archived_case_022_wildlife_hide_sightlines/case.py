"""Seven parallel photographs with full matched authoring controls for the hide."""

from collections.abc import Iterator
from pathlib import Path
from typing import Self

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    AFFECTED_CAPTURES,
    AXES,
    FRAME_CENTERS,
    OPTIONS,
    QUESTION,
    ROLE_NAMES,
    SIZE,
    Vec3,
    World,
    capture_state,
    scene_layout,
)


class HideCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for cap in super().captures(stage):
            if not cap.private:
                if cap.variant == "base" or stage == "dressed":
                    yield cap
            elif stage == "dressed" and cap.variant == "base":
                role, world = capture_state(cap.variant, cap.view.id)
                if role in AFFECTED_CAPTURES[world.name]:
                    yield cap


def position(role: int, world: World) -> tuple[Vec3, Vec3, float]:
    if role <= 2:
        x, y = FRAME_CENTERS[role]
        x += world.chart_shift
        a, b = AXES[role]
        nx, ny = -b, a
        return (x - 1.15 * nx, y - 1.15 * ny, 1.46), (x, y, 1.46), 4.99
    if role == 3:
        return (-0.63, 10.38, 16.0), (-0.63, 10.38, 0), 12.2
    if role == 4:
        return (0.0, -0.05, 17.5), (0.0, -0.05, 0), 25.35
    if role == 5:
        return (0, -9.25, 2.13), (0, 0, 2.13), 8.70
    y = world.front[0] if role == 6 else world.rear[0]
    return (0, y - 0.79, 2.13), (0, y, 2.13), 8.70


def camera(index: int) -> View:
    role, world = capture_state("base", index)
    eye, look, _ = position(role, world)
    return View(index, f"{ROLE_NAMES[role - 1]} {index:02}", eye, look, 35)


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.render import (
        assembly,
    )

    return assembly(layout, request, preset)


def draw(_case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.diagram import (
        draw_plan,
    )

    if layout != scene_layout():
        raise ValueError("The private plan uses a different layout.")
    draw_plan(output)


CASE = HideCase(
    id="wildlife_hide_sightlines",
    title="Wildlife hide sightline survey",
    question=QUESTION,
    options=OPTIONS,
    query="registered_dual_bearing_and_finite_beveled_sightline",
    layout=scene_layout,
    source_views=tuple(camera(n) for n in range(1, 8)),
    private_views=tuple(camera(n) for n in range(8, 50)),
    presets={
        "prototype": RenderPreset(1120, 672, 6, 2),
        "realistic": RenderPreset(1600, 960, 6, 3),
        "dressed": RenderPreset(*SIZE, 6, 4),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw, build_scene=assemble),
)
