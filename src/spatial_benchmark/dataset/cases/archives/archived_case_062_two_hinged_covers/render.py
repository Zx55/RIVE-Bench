"""Photograph each cover, frame or spare on its own workshop tabletop."""

from dataclasses import replace
from typing import TYPE_CHECKING

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_exhibit import exhibit_render
from spatial_benchmark.dataset.case import RenderPreset

if TYPE_CHECKING:
    from bpy.types import Object, Scene


def build_scene(
    config: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    full = exhibit_render.session(config, request, preset)

    def isolated(capture: Capture) -> tuple[CaptureSession, Capture]:
        world = config["worlds"][capture.variant]
        plate = world["plates"][capture.view.id - 1]
        scope = {"worlds": {capture.variant: {"plates": [plate]}}}
        local = exhibit_render.session(scope, request, preset)
        return local, replace(capture, view=replace(capture.view, id=1))

    def prepare(capture: Capture) -> "Scene":
        local, photo = isolated(capture)
        state = local.prepare_capture(photo)
        state.objects["Survey plate 1"].name = capture.view.name
        return state

    def inspect(scene: "Scene", camera: "Object", capture: Capture) -> Record:
        local, photo = isolated(capture)
        assert local.inspect_capture is not None
        return local.inspect_capture(scene, camera, photo)

    return CaptureSession(prepare, inspect, finish_pool=full.finish_pool)
