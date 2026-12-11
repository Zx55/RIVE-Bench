"""Build the workshop and validate each calibrated capture."""

from math import radians
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.capture_evidence import (
    chart_features,
    contact_faces,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.fixtures import (
    gauges,
    pedestal,
    plates,
    rack_frame,
    shoe,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import (
    FILM,
    world_name,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.steel import (
    Obj,
    palette,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.workshop import (
    clutter,
    walls,
)

Scene = bpy.types.Scene


def scene_for(world: Record, request: RenderRequest, preset: RenderPreset) -> Scene:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.seed = 88
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.79, 0.82, 0.87, 1)
    ambient.inputs["Strength"].default_value = 0.75

    for (x, y, z), size, energy in (
        ((-1.03, -2.75, 3.65), 2.8, 590),
        ((1.03, -1.27, 3.67), 2.3, 485),
        ((5.08, -0.68, 3.21), 2.2, 390),
        ((0, -3.45, 1.28), 2.8, 220),
    ):
        obj = area((x, y, z), size, energy)
        if z < 2:
            obj.rotation_euler = (
                (Vector((0, 0, 1.10)) - obj.location)
                .to_track_quat("-Z", "Y")
                .to_euler()
            )

    materials = palette(request.stage != "prototype")
    walls(materials)
    rack_frame(materials)
    for i, height in enumerate(world["top"]):
        pedestal(i, height, materials)
    for i, height in enumerate(world["lower"]):
        shoe(i, height, materials)
    plates(world, materials)
    gauges(world, materials)
    if request.extra_clutter:
        clutter(materials)
    return scene


def rack(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: str | None = None
    scene: Scene

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene
        key = world_name(capture.variant, capture.view.id)
        if key != active:
            scene = scene_for(layout["worlds"][key], request, preset)
            active = key
        scene.render.resolution_x, scene.render.resolution_y = FILM[
            capture.view.id % 10
        ].size
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role = capture.view.id % 10
        film = FILM[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = film.width
        camera.rotation_mode = "QUATERNION"
        camera.rotation_quaternion = (
            Vector(film.aim) - Vector(film.eye)
        ).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(film.roll))
        bpy.context.view_layer.update()
        name = world_name(capture.variant, capture.view.id)
        world = layout["worlds"][name]
        found = (
            contact_faces(scene, camera, world, role == 1)
            if role <= 2
            else chart_features(scene, camera, world, role == 4)
        )
        return found | {
            "world": name,
            "original": role,
            "answer": world["answer"],
            "projection": camera.data.type,
            "image_size": list(film.size),
            "ortho_width_m": round(camera.data.ortho_scale, 6),
            "camera_normal": list(
                camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
            ),
        }

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "captures_inspected": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
