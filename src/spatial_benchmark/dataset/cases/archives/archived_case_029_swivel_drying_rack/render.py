"""CPU photographs, matching camera poses, and visible rack landmarks."""

from collections import defaultdict
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as bg
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import BORDERS, geometry, peg, phase, state
from .mesh import Surfaces
from .scene_parts import build


def linear(hex_channel: str) -> float:
    value = int(hex_channel, 16) / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def material(tint: str, section: str) -> Material:
    result = bpy.data.materials.new(f"{section} #{tint}")
    result.use_nodes = True
    nodes = result.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    color = tuple(linear(tint[i : i + 2]) for i in (0, 2, 4))
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = 0.065
    shader.inputs["Roughness"].default_value = 0.54
    if "wall hook " in section:
        shader.inputs["Metallic"].default_value = 0.32
        shader.inputs["Roughness"].default_value = 0.33
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 71 if section.startswith("Enclosed") else 52
    noise.inputs["Detail"].default_value = 2
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.13
    bump.inputs["Distance"].default_value = 0.004
    result.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    result.node_tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return result


def mesh_surfaces(shape: Surfaces) -> None:
    groups = defaultdict(list)
    for coords, color, group in shape.faces:
        groups[group].append((coords, color))
    for group, faces in sorted(groups.items()):
        verts, polys, colors, seen = [], [], {}, {}
        for corners, tint in faces:
            poly = []
            for corner in corners:
                point = tuple(round(float(v), 8) for v in corner)
                if point not in seen:
                    seen[point] = len(verts)
                    verts.append(point)
                poly.append(seen[point])
            polys.append(poly)
            colors.setdefault(tint, len(colors))
        mesh = bpy.data.meshes.new(group)
        mesh.from_pydata(verts, [], polys)
        mesh.update()
        obj = bpy.data.objects.new(group, mesh)
        bpy.context.collection.objects.link(obj)
        for tint in colors:
            mesh.materials.append(material(tint, group))
        for poly, (_, tint) in zip(mesh.polygons, faces, strict=True):
            poly.material_index = colors[tint]


def dress(s: Surfaces) -> None:
    s.section = "Window frame, utility trim and folded towels"
    s.box(-1.76, 1.76, -2.34, 0.139, 3.18, 3.31, "e1dfd0")
    s.box(-1.615, 1.615, -0.041, -0.010, 1.60, 1.63, "b7a898")
    s.box(-1.61, 1.61, -0.062, -0.032, 1.597, 1.615, "b8a892")
    s.box(0.72, 1.55, -0.024, -0.007, 1.71, 2.27, "a3b4ae")
    for x in (0.72, 1.14, 1.55):
        s.box(x - 0.026, x + 0.026, -0.047, -0.021, 1.69, 2.288, "e6e1d0")
    for z in (1.70, 1.99, 2.28):
        s.box(0.69, 1.58, -0.044, -0.021, z - 0.025, z + 0.025, "e9e3d3")
    s.box(0.67, 1.60, -0.15, -0.029, 1.67, 1.70, "dad3bd")
    s.box(1.24, 1.50, -0.507, -0.315, 0.894, 0.932, "e3dcca")
    for i in range(3):
        z = 0.934 + 0.036 * i
        s.box(
            1.25 - 0.009 * i,
            1.49 - 0.008 * i,
            -0.504 - 0.004 * i,
            -0.32,
            z,
            z + 0.034,
            ("a6b4a2", "d1c1a7", "c2b3a2")[i],
        )
    s.cylinder((1.39, -0.99, 0.192), 0.163, 0.379, "9d9787", rim_radius=0.212, sides=36)
    s.cylinder((1.39, -0.99, 0.390), 0.191, 0.025, "b1a697", sides=36)
    s.cylinder((1.39, -0.99, 0.406), 0.182, 0.009, "a29e8f", sides=36)
    s.box(-1.617, -1.342, -1.27, -0.98, 0.003, 0.031, "b9a58e")
    s.box(-1.617, -1.342, -1.27, -0.98, 0.032, 0.073, "a99b85")


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("Use the reviewed drying-rack test and parking layout.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 83
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.72
        scene.world.use_nodes = True
        world = scene.world.node_tree.nodes.get("Background")
        world.inputs["Color"].default_value = (0.85, 0.86, 0.91, 1)
        world.inputs["Strength"].default_value = 0.40
        area((0.04, -0.95, 2.77), 2.45, 136)
        area((-1.13, -1.65, 2.51), 1.23, 84)
        area((1.15, -0.18, 2.29), 0.91, 57)

        shape = build(state(capture.variant, capture.view.id), phase(capture.view.id))
        if preset.background_clutter or request.extra_clutter:
            dress(shape)
        mesh_surfaces(shape)
        role = capture.view.id % 10
        v = capture.view
        cam = bg.perspective(v.eye, v.look_at, v.lens_mm)
        cam.name = v.name
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 24
        cam.data.clip_start = 0.035
        if role in (1, 2, 3):
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 746 / (410 if role == 3 else 490)
            if role in (1, 2):
                cam.rotation_euler = (0, 0, 0)
            else:
                cam.location += cam.rotation_euler.to_quaternion() @ Vector(
                    (0, 0.346, 0)
                )
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1056, x1 / 1056
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 746,
            1 - y0 / 746,
        )
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        w = state(capture.variant, capture.view.id)
        world_state = plan["worlds"][w]
        pose = phase(capture.view.id)
        point = peg(w, pose)
        parked = peg(w, "park")
        x0, y0, x1, y1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        witnesses = {}
        if role in (1, 2):
            witnesses = {
                "peg_cap": point,
                "pivot": (0, -0.46, 1.469),
                "wall_datum": (0, -0.074, 1.455),
            }
        elif role == 3:
            parks = world_state.get("park", plan["park"])
            stop_abs_x = plan["park_fixtures"]["receiver_abs_x"]
            witnesses = {
                "upper_catch": (parks["upper"] * stop_abs_x, -0.416, 1.30),
                "lower_catch": (parks["lower"] * stop_abs_x, -0.416, 0.95),
            } | {
                f"hook_{key}": (
                    hook["x"],
                    plan["hook_yz"][0],
                    plan["hook_yz"][1] + 0.017,
                )
                for key, hook in plan["hooks"].items()
            }
        else:
            witnesses = {"spring_clip": (-1.388, -0.445, 0.935)}

        marks = {}
        visible = {}
        deps = bpy.context.evaluated_depsgraph_get()
        for key, p in witnesses.items():
            q = world_to_camera_view(scene, camera, Vector(p))
            marks[key] = [
                round((q.x - x0 / 1056) * width, 3),
                round((1 - q.y - y0 / 746) * height, 3),
            ]
            if camera.data.type == "ORTHO":
                local = camera.matrix_world.inverted() @ Vector(p)
                ray = camera.matrix_world @ Vector(
                    (local.x, local.y, -camera.data.clip_start)
                )
                step = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
                distance = (Vector(p) - ray).length + 0.015
            else:
                ray = camera.location
                end = Vector(p) - ray
                step = end.normalized()
                distance = end.length + 0.015
            hit, _, _, _, ob, _ = scene.ray_cast(deps, ray, step, distance=distance)
            visible[key] = ob.name if hit else None

        clip_z = (camera.matrix_world.inverted() @ Vector(point)).z
        return {
            "role": role,
            "world": w,
            "pose": pose,
            "device": scene.cycles.device,
            "peg_xyz_mm": [round(n * 1000) for n in point],
            "parked_xyz_mm": [round(n * 1000) for n in parked],
            "front_peg_clipped": role == 3 and clip_z > -camera.data.clip_start,
            "image_dimensions": [
                round((x1 - x0) * width / 1056),
                round((y1 - y0) * height / 746),
            ],
            "marks": marks,
            "visible_groups": visible,
        }

    def finish(_root: Path, results: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in results
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
