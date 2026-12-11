"""Orient labels on the native rear and top-facing survey surfaces."""

from __future__ import annotations

from dataclasses import replace
from math import pi
from typing import TYPE_CHECKING

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

if TYPE_CHECKING:
    from bpy.types import Scene

DEPTH_LABELS = {"SLIDE 0", "MASK", "SIGN 12"}


def build(
    layout: Record, _request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    from spatial_benchmark.dataset.authoring.service_scene_render import session

    original = session(layout, preset)

    def prepare(capture: Capture) -> Scene:
        scene = original.prepare_capture(capture)
        labels = {
            (item["text"], tuple(round(x, 4) for x in item["point"])): item["face"]
            for item in layout["worlds"][capture.variant]["solids"]
            if item["kind"] == "text"
        }
        for obj in scene.objects:
            if obj.type != "FONT":
                continue
            key = (obj.data.body, tuple(round(x, 4) for x in obj.location))
            if labels.get(key) == "back":
                obj.rotation_euler = (pi / 2, 0, pi)
            elif obj.data.body in DEPTH_LABELS:
                obj.rotation_euler.z = pi / 2
        return scene

    return replace(original, prepare_capture=prepare)
