"""Watering-wand authoring contract."""

from collections.abc import Iterator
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
from spatial_benchmark.dataset.cases.case_007_watering_wand.diagram import diagram
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    FOCAL,
    OPT_SIZE,
    OPTIONS,
    PRIVATE,
    QUERY,
    QUESTION,
    ROLES,
    SOURCE,
    WORLDS,
    chart_frame,
    decode,
    geometry,
)

from .profile import PROFILE


class WandCase(CaseDefinition):
    def captures(self: Self, stage: str) -> Iterator[Capture]:
        for capture in super().captures(stage):
            if not capture.private or (
                stage == "dressed" and capture.variant == "base"
            ):
                yield capture


def camera(view_id: int) -> View:
    role, name, covered = decode("base", view_id)
    label = ROLES[role - 1]
    label = (
        label
        if view_id in SOURCE
        else f"{label} {name}{' covered' if covered else ''} {view_id}"
    )
    if role <= 2:
        hood = WORLDS[name].hoods[role - 1]
        eye = hood.camera()
        dx, dy = hood.forward()
        return View(
            view_id,
            label,
            eye,
            (eye[0] + dx, eye[1] + dy, eye[2]),
            36 * FOCAL[role - 1] / OPT_SIZE[0],
        )

    x, y, _ = chart_frame(role)
    if role < 5:
        return View(view_id, label, (x, y, 10), (x, y, 0), 50)
    return View(view_id, label, (x, -7, y), (x, 6, y), 50)


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.cases.case_007_watering_wand.render import atelier

    return atelier(layout, request, preset)


CASE = WandCase(
    difficulty_profile=PROFILE,
    id="watering_wand_inspection",
    title="Watering-wand inspection",
    question=QUESTION,
    options=OPTIONS,
    layout=geometry,
    query=QUERY,
    source_views=tuple(map(camera, SOURCE)),
    private_views=tuple(map(camera, PRIVATE)),
    presets={
        "prototype": RenderPreset(1300, 970, 4, 9),
        "realistic": RenderPreset(1300, 970, 9, 9),
        "dressed": RenderPreset(1300, 970, 12, 9),
    },
    supports_extra_clutter=True,
    hooks=CaseHooks(draw_text=diagram, build_scene=assemble),
)
