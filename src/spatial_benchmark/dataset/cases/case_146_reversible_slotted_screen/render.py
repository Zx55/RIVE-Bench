"""Fix the visualization tabs to the loose leaf's photographed face."""

from math import pi

import bpy

from spatial_benchmark.dataset.authoring.service_scene_render import (
    pixel,
    session as ordinary,
)
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset

SEEN = (
    "looseO",
    "looseY",
    "leftOuter",
    "rightOuter",
    "slotLo",
    "slotHi",
    "slotUp",
    "slotDown",
)


def session(plan: Record, preset: RenderPreset) -> CaptureSession:
    base = ordinary(plan, preset)

    def prepare(capture: Capture) -> bpy.types.Scene:
        scene = base.prepare_capture(capture)
        for key in SEEN:
            scene.objects[key].rotation_euler = (0, pi / 2, 0)
        for item in scene.objects:
            if item.name.startswith("Continuous acoustic sheet"):
                item.modifiers.clear()
            if item.type == "FONT" and 19.84 < item.location.x < 19.86:
                item.rotation_euler = (pi / 2, 0, -pi / 2)
        return scene

    def inspect(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture
    ) -> Record:
        data = base.inspect_capture(scene, camera, capture)
        for key, row in data["marks"].items():
            if key not in SEEN:
                continue
            x, y, z = scene.objects[key].location
            center = pixel(scene, camera, (x - 0.0115, y, z))
            edge = pixel(scene, camera, (x - 0.0115, y + 0.074, z))
            row.update(center=center, radius=max(8, abs(center[0] - edge[0])))
        return data

    return CaptureSession(prepare, inspect, finish_pool=base.finish_pool)
