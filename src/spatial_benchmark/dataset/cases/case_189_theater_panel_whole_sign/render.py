"""Face-mounted witness tabs lie on true finite panels."""

from math import pi
import bpy

from spatial_benchmark.dataset.authoring.service_scene_render import (
    session as ordinary,
    pixel,
)
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset


def face(key: str) -> int:
    if key in {"nearfront", "nearback", "farfront", "farback"}:
        return 0
    if key.startswith(("near", "sign")):
        return -1
    if key.startswith("far"):
        return 1
    return 0


def session(layout: Record, preset: RenderPreset) -> CaptureSession:
    base = ordinary(layout, preset)

    def prep(capture: Capture) -> bpy.types.Scene:
        scene = base.prepare_capture(capture)
        for k in layout["worlds"][capture.variant]["marks"]:
            if face(k):
                scene.objects[k].rotation_euler.y = pi / 2
        return scene

    def inspect(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture
    ) -> Record:
        result = base.inspect_capture(scene, camera, capture)
        for key, bounds in result["marks"].items():
            sign = face(key)
            if sign == 0:
                continue
            x, y, z = scene.objects[key].location
            x += sign * 0.0115
            center = pixel(scene, camera, (x, y, z))
            right = pixel(scene, camera, (x, y + 0.039, z))
            bounds.update(center=center, radius=max(7, abs(right[0] - center[0])))
        return result

    return CaptureSession(prep, inspect, finish_pool=base.finish_pool)
