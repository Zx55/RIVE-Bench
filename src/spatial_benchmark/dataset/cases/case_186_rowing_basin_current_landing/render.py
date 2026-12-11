"""Capture the same unpowered float and trial boat one beat apart."""

from pathlib import Path

import bpy

from spatial_benchmark.dataset.authoring.service_scene_render import (
    session as service,
    pixel,
)
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

KEYS = {"cork": "Drift Cork", "kayak": "Trial Kayak"}


def session(layout: Record, preset: RenderPreset) -> CaptureSession:
    base = service(layout, preset)
    memo = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        scene = base.prepare_capture(capture)
        if capture.variant not in memo:
            memo[capture.variant] = {
                k: tuple(obj.location)
                for k, obj in scene.objects.items()
                if k in KEYS or k.startswith(tuple(KEYS.values()))
            }
        drift = layout["worlds"][capture.variant]["witness"]["drift"] / 1000
        index = capture.view.id
        steps = {
            "cork": (0, drift) if index == 4 else (0, 0),
            "kayak": (1, -0.125) if index == 6 else (0, 0),
        }
        for name, xyz in memo[capture.variant].items():
            group = next(k for k, v in KEYS.items() if name == k or name.startswith(v))
            dx, dy = steps[group]
            obj = scene.objects[name]
            obj.location = (xyz[0] + dx, xyz[1] + dy, xyz[2])
            obj.hide_render = group == "cork" and index not in (2, 4)
        return scene

    def inspect(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture
    ) -> Record:
        result = base.inspect_capture(scene, camera, capture)
        for name in KEYS.keys() & result["marks"].keys():
            x, y, z = scene.objects[name].location
            result["marks"][name]["center"] = pixel(scene, camera, (x, y, z + 0.0115))
        result["periodic_snapshot"] = capture.view.id
        return result

    def finish(root: Path, shots: list[RenderedCapture]) -> Record:
        return base.finish_pool(root, shots)

    return CaptureSession(prepare, inspect, finish_pool=finish)
