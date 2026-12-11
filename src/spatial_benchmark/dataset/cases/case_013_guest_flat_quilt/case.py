"""Build the seven role cameras and physical matched completions for the quilt."""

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
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import (
    HALL,
    OPTIONS,
    QUESTION,
    SETUP,
    SIZE,
    STAGES,
    scene_layout,
)

from .profile import PROFILE


class QuiltCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for cap in super().captures(stage):
            if (cap.variant == "base" and (not cap.private or stage == "dressed")) or (
                cap.variant == "twin" and not cap.private
            ):
                yield cap


def position(
    role: int,
) -> tuple[tuple[float, float, float], tuple[float, float, float], int]:
    if role in SETUP:
        x, y, _ = SETUP[role]
        return {
            1: ((x + 0.16, y - 0.9, 4.9), (x, y, 0.86), 30),
            2: ((x - 0.08, y - 2.7, 4.62), (x, y, 1.10), 31),
            3: ((x + 2.67, y - 0.08, 4.62), (x, y, 1.10), 31),
        }[role]
    x, y = HALL
    if role == 4:
        return (x + 0.10, y - 2.55, 3.95), (x, y - 1.0, 0.19), 28
    if role == 7:
        return (x - 0.20, y - 1.05, 4.45), (x, y - 0.19, 0.44), 28
    return (x + 0.11, y - 1.59, 4.28), (x, y - 0.17, 0.52), 28


def camera(index: int) -> View:
    role = (index - 1) % 7 + 1
    eye, aim, lens = position(role)
    return View(
        index,
        STAGES[role] + (" · retained-role completion" if index > 7 else ""),
        eye,
        aim,
        lens,
    )


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.render import (
        assembly,
    )

    return assembly(layout, request, preset)


def draw(_case: CaseDefinition, layout: Record, output: Path) -> None:
    from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.diagram import (
        draw_plan,
    )

    if layout != scene_layout():
        raise ValueError("The text prototype refers to a different quilt layout.")
    draw_plan(output)


CASE = QuiltCase(
    difficulty_profile=PROFILE,
    id="guest_flat_quilt",
    title="The guest flat quilt",
    question=QUESTION,
    options=OPTIONS,
    layout=scene_layout,
    query="double_fold_destination_and_layer_projection",
    source_views=tuple(camera(role) for role in range(1, 8)),
    private_views=tuple(camera(role) for role in range(8, 15)),
    presets={
        "prototype": RenderPreset(*SIZE, 6, 3),
        "realistic": RenderPreset(*SIZE, 6, 6),
        "dressed": RenderPreset(*SIZE, 8, 9),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=draw, build_scene=assemble),
)
