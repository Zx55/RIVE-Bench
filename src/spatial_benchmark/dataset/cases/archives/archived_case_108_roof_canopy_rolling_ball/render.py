"""Add the actual nonhorizontal sheet to the shared native fixture rendering."""

import bpy

from spatial_benchmark.dataset.authoring.service_scene_render import (
    session as service_session,
    surface,
)
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset


def session(layout: Record, preset: RenderPreset) -> CaptureSession:
    shared = service_session(layout, preset)

    def prepare(capture: Capture) -> bpy.types.Scene:
        scene = shared.prepare_capture(capture)
        if "Single planar canopy sheet" in scene.objects:
            return scene
        data = layout["worlds"][capture.variant]
        sheet = next(s for s in data["solids"] if s["kind"] == "canopy_sheet")
        corners = sheet["corners"]
        vertices = corners + [(x, y, z - 0.085) for x, y, z in corners]
        faces = (
            (0, 1, 2, 3),
            (7, 6, 5, 4),
            (0, 4, 5, 1),
            (1, 5, 6, 2),
            (2, 6, 7, 3),
            (3, 7, 4, 0),
        )
        mesh = bpy.data.meshes.new("Single planar canopy sheet")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(obj)
        mesh.materials.append(surface({}, tuple(sheet["color"])))
        return scene

    return CaptureSession(
        prepare, shared.inspect_capture, finish_pool=shared.finish_pool
    )
