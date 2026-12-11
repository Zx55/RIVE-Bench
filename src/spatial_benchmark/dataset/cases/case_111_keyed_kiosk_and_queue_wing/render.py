"""Face the marked registration tabs toward each hardware camera."""

from math import pi

import bpy

from spatial_benchmark.dataset.authoring.service_scene_render import session as standard
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit_render import pixel
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset

HEIGHT_MARKS = ("wingBaseBand", "wingSightLevel", "wingTopBand")


def session(layout: Record, preset: RenderPreset) -> CaptureSession:
    base = standard(layout, preset)

    def prepare(capture: Capture) -> bpy.types.Scene:
        scene = base.prepare_capture(capture)
        for item in scene.objects:
            if item.type == "FONT" and item.data.body in ("+X", "+Y"):
                item.rotation_euler = (pi / 2, 0, 3 * pi / 4)
            elif (
                item.type == "FONT"
                and item.location.z > 1.99
                and item.data.body.startswith(("X 3.25", "X 4.75", "Y 3.72"))
            ):
                item.rotation_euler = (pi / 2, 0, -pi / 2)
                item.location.z -= 0.133
            elif item.type == "FONT" and item.data.body == "Z 1.55 m":
                item.rotation_euler = (pi / 2, 0, -pi / 2)
            elif item.name in HEIGHT_MARKS:
                item.rotation_euler = (0.0, pi / 2, 0.0)
            elif item.name.startswith(
                (
                    "Fitted opaque queue wing",
                    "Uninstalled actual white stripe",
                    "Installed actual white stripe",
                )
            ):
                item.modifiers.clear()
        return scene

    def inspect(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture
    ) -> Record:
        data = base.inspect_capture(scene, camera, capture)
        for key in HEIGHT_MARKS:
            if key in data["marks"]:
                x, y, z = scene.objects[key].location
                center = pixel(scene, camera, (x - 0.0115, y, z))
                edge = pixel(scene, camera, (x - 0.0115, y + 0.051, z))
                data["marks"][key] = {
                    "center": center,
                    "radius": abs(center[0] - edge[0]),
                }
        return data

    return CaptureSession(prepare, inspect, finish_pool=base.finish_pool)
