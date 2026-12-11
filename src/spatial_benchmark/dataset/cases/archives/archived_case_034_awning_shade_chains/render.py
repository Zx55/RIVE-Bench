"""Native CPU views of the chain hardware and fabric tangent."""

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

from .layout import BORDERS, SCALE, code, geometry, population, set_camera, winding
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
    color = tuple(linear(tint[i : i + 2]) for i in (0, 2, 4))
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = 0.065
    shader.inputs["Roughness"].default_value = 0.54
    if "sleeve" in section or "drum" in section:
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
    s.section = "Awning shop trim, shelf and fabric rolls"
    s.box(-1.49, 1.53, -1.53, 1.52, 2.98, 3.12, "ded4bc")
    for y in (-1.40, 1.38):
        s.box(-1.347, -1.314, y - 0.034, y + 0.032, 0.06, 2.90, "a88e66")
    s.box(-1.316, -1.298, 0.75, 1.18, 1.05, 1.44, "bca784")
    s.box(-1.307, -1.290, 0.776, 1.15, 1.078, 1.426, "899187")
    for i in range(5):
        z = 1.082 + i * 0.063
        s.box(-1.295, -1.274, 0.786, 1.138, z, z + 0.035, "8d9382")
    for y, z, r, tint in (
        (-1.20, 0.981, 0.078, "9d7d5d"),
        (-1.010, 0.971, 0.061, "7d8e80"),
        (1.13, 0.980, 0.069, "a28b75"),
    ):
        s.cylinder((-1.18, y, z), r, 0.141, tint, sides=30)
        s.cylinder((-1.18, y, z + 0.076), r + 0.003, 0.015, "a69a7f", sides=30)
    for y in (-0.78, -0.58, 0.82, 1.02):
        s.box(-1.312, -1.268, y - 0.046, y + 0.041, 0.903, 0.941, "8c765a")


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("Use the reviewed separated roller and fabric layout.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 89
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.55
        scene.world.use_nodes = True
        env = scene.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.85, 0.87, 0.90, 1)
        env.inputs["Strength"].default_value = 0.42
        area((0.31, -0.13, 2.87), 1.27, 125)
        area((1.17, -0.73, 2.82), 0.85, 76)
        area((-0.88, 0.37, 2.82), 1.16, 95)
        role = capture.view.id % 10
        kind = population(capture.variant, capture.view.id)
        state = plan["worlds"][kind]
        shape = build(state)
        if preset.background_clutter or request.extra_clutter:
            dress(shape)
        mesh_surfaces(shape)
        eye, aim = set_camera(role, state)
        cam = bg.perspective(eye, aim, capture.view.lens_mm)
        cam.name = capture.view.name
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.ortho_scale = 744 / SCALE[role]
        cam.data.clip_start = 0.021
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1014, x1 / 1014
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 744,
            1 - y0 / 744,
        )
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        idx = capture.view.id
        role = idx % 10
        kind = population(capture.variant, idx)
        state = plan["worlds"][kind]
        yvalues = plan["rollers"]
        r = plan["drive_radius"]
        x = plan["drive_x"]
        marked = state["marked"]
        marks: dict[str, Point] = {}
        if role == 1:
            center = yvalues[marked]["y"] - r
            crimp = plan["lower_crimp_z"]
            marks = {
                "grip": (x + 0.051, center, plan["grip_z"]),
                "first_sleeve": (x + 0.025, center, crimp - 0.038),
                "sleeve_gap": (x, center, crimp),
                "last_sleeve": (x + 0.025, center, crimp + 0.038),
            }
        elif role == 2:
            marks = {
                "return_repair": (x + 0.025, yvalues["plain"]["y"] + r, 1.320),
                "plain_guide": (0.693, 0.537, 1.355),
            }
        elif role == 3:
            for name, vals in yvalues.items():
                y, z = vals["y"], vals["z"]
                crimp = plan["upper_crimp_z"]
                marks.update(
                    {
                        f"{name}_drum": (x + 0.084, y, z),
                        f"{name}_pattern": (x + 0.027, y - r, crimp - 0.038),
                        f"{name}_gap": (x, y - r, crimp),
                        f"{name}_swatch": (0.718, y + 0.170, z + 0.070),
                        f"{name}_pull_lead": (x, y - r, 1.861),
                        f"{name}_return_lead": (x, y + r, 1.861),
                    }
                )
        else:
            for name, vals in yvalues.items():
                y, z = vals["y"], vals["z"]
                offset = plan["fabric_radius"] * winding(name, state)
                marks[f"{name}_spindle"] = (plan["roller_x"][1] - 0.031, y, z)
                marks[f"{name}_tangent"] = (
                    plan["roller_x"][1] - 0.014,
                    y + offset,
                    z - 0.207,
                )

        pixels, seen = {}, {}
        x0, y0, x1, y1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        deps = bpy.context.evaluated_depsgraph_get()
        axes = camera.matrix_world.to_quaternion()
        right = axes @ Vector((1, 0, 0))
        forward = axes @ Vector((0, 0, -1))
        for key, p in marks.items():
            target = Vector(p)
            projection = world_to_camera_view(scene, camera, target)
            pixels[key] = [
                round((projection.x - x0 / 1014) * width, 3),
                round((1 - projection.y - y0 / 744) * height, 3),
            ]
            relative = camera.matrix_world.inverted() @ target
            start = camera.matrix_world @ Vector(
                (relative.x, relative.y, -camera.data.clip_start)
            )
            hit, _, _, _, obj, _ = scene.ray_cast(
                deps, start, forward, distance=(target - start).length + 0.018
            )
            seen[key] = obj.name if hit else None
        return {
            "role": role,
            "physical_world": kind,
            "device": scene.cycles.device,
            "image_right_y": round(right.y, 7),
            "camera_x": float(camera.location.x),
            "rims_mm": {
                name: round(1000 * plan["fabric_radius"] * winding(name, state))
                for name in yvalues
            },
            "pull_leg_mm": round(1000 * r * plan["pulled_leg"]),
            "codes": {name: code(name, state) for name in yvalues},
            "marked": marked,
            "pixels": pixels,
            "visible_mesh": seen,
        }

    def finish(_root: Path, results: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in results
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
