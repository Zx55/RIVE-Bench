"""Native CPU photographs of the two stockroom divider stations."""

from collections import defaultdict
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from math import cos, sin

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

from .layout import BORDERS, SCALE, camera, geometry, pattern, population
from .mesh import Point, Surfaces
from .scene_parts import build


def linear(hex_channel: str) -> float:
    value = int(hex_channel, 16) / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def material(tint: str, section: str) -> Material:
    result = bpy.data.materials.new(f"{section} #{tint}")
    result.use_nodes = True
    nodes = result.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    if section == "neighbor live divider and flange":
        tint = {
            "729083": "6c899e",
            "7c998c": "7c98ad",
            "6b887b": "57778e",
            "8daba2": "91a8b4",
        }.get(tint, tint)
    color = tuple(linear(tint[i : i + 2]) for i in (0, 2, 4))
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = 0.065
    shader.inputs["Roughness"].default_value = 0.54
    if "stud" in section:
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
    s.section = "Stockroom trims, paper and shelving"
    s.box(-1.74, 4.07, -2.94, 1.32, 2.76, 2.89, "e2d9c4")
    s.box(-1.59, 3.99, 1.132, 1.18, 1.535, 1.594, "af997b")
    s.box(-1.61, -1.38, -0.50, 0.29, 0.015, 1.135, "9a9e86")
    s.box(-1.625, -1.357, -0.515, 0.304, 1.129, 1.173, "a9987a")
    for i in range(4):
        z = 1.177 + i * 0.053
        s.box(
            -1.609,
            -1.386,
            -0.235,
            0.163,
            z,
            z + 0.048,
            ("a5a48d", "e0d6b7", "aca28b", "d0c4a4")[i],
        )
    for x, y, r, z in (
        (1.40, -0.11, 0.107, 0.401),
        (2.24, 0.09, 0.092, 0.28),
        (3.11, 0.121, 0.098, 0.345),
    ):
        s.cylinder((x, y, z * 0.5), r, z, "a59a77", rim_radius=r + 0.017, sides=28)
        s.cylinder((x, y, z + 0.006), r + 0.009, 0.012, "b2a684", sides=28)


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("Use the reviewed roll-front shelf geometry.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 92
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.55
        scene.world.use_nodes = True
        world = scene.world.node_tree.nodes.get("Background")
        world.inputs["Color"].default_value = (0.84, 0.86, 0.89, 1)
        world.inputs["Strength"].default_value = 0.42
        area((0.28, -1.34, 2.55), 1.42, 115)
        area((2.32, -0.44, 2.53), 1.20, 88)
        light = area((0.62, 0.86, 1.14), 2.06, 40)
        light.rotation_euler = (
            Vector((0, -0.85, 0.21)).to_track_quat("-Z", "Y").to_euler()
        )

        role = capture.view.id % 10
        if role == 3:
            fill = area((plan["neighbor_x"], 0.72, 1.10), 1.45, 35)
            fill.rotation_euler = (
                Vector((0, -0.71, 0.24)).to_track_quat("-Z", "Y").to_euler()
            )
        id = population(capture.variant, capture.view.id)
        state = plan["worlds"][id]
        shape = build(state)
        if preset.background_clutter or request.extra_clutter:
            dress(shape)
        mesh_surfaces(shape)
        eye, aim = camera(role, state)
        cam = bg.perspective(eye, aim, capture.view.lens_mm)
        cam.name = capture.view.name
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.ortho_scale = 760 / SCALE[role]
        cam.data.clip_start = 0.023
        if role == 4:
            cam.rotation_euler = (0, 0, 0)
        if role in (2, 3):
            theta = 0.30
            cam.rotation_euler = Matrix(
                ((cos(theta), 0, sin(theta)), (0, -1, 0), (sin(theta), 0, -cos(theta)))
            ).to_euler()
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1070, x1 / 1070
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 760,
            1 - y0 / 760,
        )
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        idx = capture.view.id
        role = idx % 10
        id = population(capture.variant, idx)
        state = plan["worlds"][id]
        centers = plan["rails"]
        x0, x1 = plan["side_faces"]
        floor = plan["floor_z"]
        case_marks: dict[str, Point] = {}
        if role == 1:
            w = state["carton_width"]
            case_marks = {
                "left_edge": (x0 - 0.001, -0.34, 1.144),
                "right_edge": (x1 + 0.001, -0.34, 1.144),
                "carton_left": (0.35 - w / 2 + 0.003, -0.572, 0.774),
                "carton_right": (0.35 + w / 2 - 0.003, -0.572, 0.774),
                "shelf_bottom": (0.47, -0.343, floor + 0.001),
            }
        elif role == 4:
            h = plan["roof_z"] + 0.01
            case_marks = {
                "left_edge": (x0 - 0.001, 0.030, h),
                "right_edge": (x1 + 0.001, 0.030, h),
            }
            for role_name, rail in centers.items():
                x = rail["x"] + plan["stud_offset"]
                case_marks[f"{role_name}_front"] = (x, -0.045, 1.505)
                case_marks[f"{role_name}_rear"] = (x, 0.183, 1.512)
        else:
            x = centers[state["installed"]]["x"] if role == 2 else plan["neighbor_x"]
            stud = x + plan["stud_offset"]
            case_marks = {
                "fixed_plate": (x + 0.020, 0.012, 1.310),
                "front_stud": (stud, -0.045, 1.367),
                "rear_washer": (stud, 0.183, 1.367),
            }

        i0, j0, i1, j1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        coords, materials = {}, {}
        rotation = cam.matrix_world.to_quaternion()
        direction = rotation @ Vector((0, 0, -1))
        deps = bpy.context.evaluated_depsgraph_get()
        for key, p in case_marks.items():
            target = Vector(p)
            uv = world_to_camera_view(scene, cam, target)
            coords[key] = [
                round((uv.x - i0 / 1070) * width, 3),
                round((1 - uv.y - j0 / 760) * height, 3),
            ]
            local = cam.matrix_world.inverted() @ target
            start = cam.matrix_world @ Vector((local.x, local.y, -cam.data.clip_start))
            hit, _, _, _, ob, _ = scene.ray_cast(
                deps, start, direction, distance=(target - start).length + 0.021
            )
            materials[key] = ob.name if hit else None

        center = centers[state["installed"]]["x"]
        half = plan["divider_thickness"] / 2
        return {
            "case_world": id,
            "role": role,
            "device": scene.cycles.device,
            "rail_styles": {n: pattern(n, state) for n in centers},
            "flange_style": pattern(state["installed"], state),
            "opening_widths_mm": [
                round(1000 * v) for v in (center - half - x0, x1 - center - half)
            ],
            "carton_width_mm": round(1000 * state["carton_width"]),
            "pixels": coords,
            "visible_mesh": materials,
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
