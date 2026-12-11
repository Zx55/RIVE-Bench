"""Native point-light photographs and finite emitter mesh checks."""

from collections import defaultdict
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from math import pi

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

from .layout import BORDERS, CAMERAS, geometry, population, project, sample_position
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
    if "socket" in section.lower():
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
    if section == "Clear hanging lines":
        transparent = nodes.new("ShaderNodeBsdfTransparent")
        path = nodes.new("ShaderNodeLightPath")
        mix = nodes.new("ShaderNodeMixShader")
        links = result.node_tree.links
        links.new(path.outputs["Is Shadow Ray"], mix.inputs[0])
        links.new(shader.outputs[0], mix.inputs[1])
        links.new(transparent.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], nodes.get("Material Output").inputs["Surface"])
    if section == "Installed light socket" and tint == "fff0c3":
        shader.inputs["Emission Strength"].default_value = 2.1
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
    s.section = "Bench supplies and storage trim"
    s.box(-1.60, -1.32, -1.24, -0.733, 0.025, 0.74, "838f83")
    s.box(-1.61, -1.31, -1.25, -0.72, 0.728, 0.759, "a28e70")
    for x, y, r, h, body in (
        (-1.48, -1.13, 0.049, 0.125, "a08069"),
        (-1.44, -0.95, 0.058, 0.143, "93a28c"),
    ):
        s.cylinder((x, y, 0.759 + h * 0.5), r, h, body, sides=26)
        s.cylinder((x, y, 0.759 + h + 0.005), r + 0.002, 0.009, "a5a087", sides=26)
    s.box(0.982, 1.46, 1.102, 1.429, 0.0, 0.69, "918e78")
    s.box(0.963, 1.472, 1.095, 1.457, 0.682, 0.732, "a08c6c")
    for i in range(3):
        s.box(
            1.056,
            1.392,
            1.178,
            1.339,
            0.735 + 0.047 * i,
            0.772 + 0.047 * i,
            ("aa9d81", "b19f85", "9e9f87")[i],
        )


def emitter_probes(x: float, h: float, r: float) -> list[Vector]:
    return [Vector((x, 0, h))] + [
        Vector((x + dx, dy, h + dz))
        for dx, dy, dz in (
            (r, 0, 0),
            (-r, 0, 0),
            (0, r, 0),
            (0, -r, 0),
            (0, 0, r),
            (0, 0, -r),
        )
    ]


def blocked_by(scene: Scene, deps, start: Vector, target: Vector) -> str | None:
    direction = (target - start).normalized()
    for _ in range(4):
        found, where, _, _, obj, _ = scene.ray_cast(
            deps, start, direction, distance=(target - start).length - 0.0002
        )
        if not found:
            return None
        if obj.name != "Clear hanging lines":
            return obj.name
        start = where + 0.003 * direction
    return "clear-line trace limit"


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError(
            "Use the reviewed stencil, two sockets and ground-plane guides."
        )

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 95
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.10
        scene.world.use_nodes = True
        env = scene.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.81, 0.86, 0.91, 1)
        env.inputs["Strength"].default_value = 0.07

        bpy.ops.object.light_add(
            type="POINT", location=(plan["lit_socket_x"], 0, plan["lamp_height"])
        )
        caster = bpy.context.object
        caster.name = "Active measured point emitter"
        caster.data.energy = 410
        caster.data.shadow_soft_size = plan["emitter_radius"]
        caster.data.color = (1.0, 0.938, 0.838)
        skylight = area((0.48, -0.47, 0.29), 0.97, 38)
        skylight.rotation_euler = (
            Vector((0.06, 0.40, 1.0)).to_track_quat("-Z", "Y").to_euler()
        )
        area((0.92, -0.88, 2.51), 1.45, 35)
        spare_fill = area((0.29, 1.60, 0.54), 0.73, 29)
        spare_fill.rotation_euler = (
            Vector((0, 0.08, 1)).to_track_quat("-Z", "Y").to_euler()
        )

        role = capture.view.id % 10
        state = plan["worlds"][population(capture.variant, capture.view.id)]
        shape = build(state)
        if preset.background_clutter or request.extra_clutter:
            dress(shape)
        mesh_surfaces(shape)
        eye, sign, zoom = CAMERAS[role]
        x, y, z = eye
        cam = bg.perspective(eye, (x, y, z + sign), capture.view.lens_mm)
        cam.name = capture.view.name
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.ortho_scale = 754 / zoom
        cam.data.clip_start = 0.012
        cam.rotation_euler = (pi if sign == 1 else 0, 0, 0)
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1052, x1 / 1052
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 754,
            1 - y0 / 754,
        )
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        kind = population(capture.variant, capture.view.id)
        state = plan["worlds"][kind]
        caster = scene.objects["Active measured point emitter"]
        old_center, old_r = project(state, plan["lit_socket_x"])
        new_center, new_r = project(state, plan["empty_socket_x"])
        marks: dict[str, Point] = {}
        if role == 1:
            x, z, r = state["disc_x"], state["height"], state["radius"]
            marks = {
                "disc_left": (x - r + 0.004, 0, z),
                "disc_right": (x + r - 0.004, 0, z),
                "lit_socket": (plan["lit_socket_x"], 0, 2.421),
                "empty_socket": (plan["empty_socket_x"], 0, 2.426),
            }
            guides = ("brick", "cream", "blue")
        elif role == 2:
            marks = {
                "shadow_left": (old_center - old_r, 0, 0.002),
                "shadow_center": (old_center, 0, 0.002),
                "shadow_right": (old_center + old_r, 0, 0.002),
            }
            guides = ("cream", "blue")
        elif role == 3:
            guides = ("brick", "cream")
            for k in plan["samples"]:
                x, y = sample_position(state, k)
                marks[f"square_{k}"] = (x, y, 0.010)
        else:
            x, y = plan["spare"]["center"]
            z, r = plan["spare"]["height"], plan["spare"]["radius"]
            marks = {
                "spare_disc": (x - r + 0.006, y, z),
                "spare_gauge": (x + 0.1, y + 0.203, 1.957),
            }
            guides = ()
        for name in guides:
            marks[f"guide_{name}"] = (
                plan["guides"][name]["x"] + 0.035,
                plan["guide_y"],
                2.495 if role == 1 else 0.030,
            )

        x0, y0, x1, y1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        pixels, visible = {}, {}
        deps = bpy.context.evaluated_depsgraph_get()
        forward = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        for key, p in marks.items():
            target = Vector(p)
            q = world_to_camera_view(scene, cam, target)
            pixels[key] = [
                round((q.x - x0 / 1052) * width, 3),
                round((1 - q.y - y0 / 754) * height, 3),
            ]
            local = cam.matrix_world.inverted() @ target
            start = cam.matrix_world @ Vector((local.x, local.y, -cam.data.clip_start))
            hit, _, _, _, obj, _ = scene.ray_cast(
                deps, start, forward, distance=(target - start).length + 0.021
            )
            visible[key] = obj.name if hit else None

        original, query = {}, {}
        r = float(caster.data.shadow_soft_size)
        h = float(caster.location.z)
        caster_x = float(caster.location.x)
        if role == 2:
            actual = emitter_probes(caster_x, h, r)
            for side in (-1, 1):
                for offset in (-0.015, 0.015):
                    point = Vector((old_center + side * (old_r + offset), 0, 0.002))
                    original[f"{side}/{offset}"] = [
                        blocked_by(scene, deps, point, ray) for ray in actual
                    ]
        if role == 3:
            moved = emitter_probes(plan["empty_socket_x"], h, r)
            for key in plan["samples"]:
                sx, sy = sample_position(state, key)
                rad = plan["square_half_side"]
                query[key] = [
                    [
                        blocked_by(
                            scene,
                            deps,
                            Vector((sx + dx * rad, sy + dy * rad, 0.012)),
                            ray,
                        )
                        for ray in moved
                    ]
                    for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1))
                ]
        return {
            "role": role,
            "world": kind,
            "device": scene.cycles.device,
            "source_xyz_mm": [round(1000 * v) for v in caster.location],
            "source_radius_mm": round(1000 * r),
            "old_shadow_mm": [round(1000 * old_center), round(1000 * old_r)],
            "new_shadow_mm": [round(1000 * new_center), round(1000 * new_r)],
            "pixels": pixels,
            "visible_mesh": visible,
            "old_radial_shadow_rays": original,
            "moved_square_rays": query,
        }

    def finish(_root: Path, rows: list[RenderedCapture]) -> Record:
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
                for row in rows
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
