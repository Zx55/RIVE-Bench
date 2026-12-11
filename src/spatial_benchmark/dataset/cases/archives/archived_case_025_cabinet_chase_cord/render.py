"""CPU Blender rendering and scoped camera audit for the chase."""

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

from .layout import ROLE, geometry, state
from .mesh import Point, Surfaces
from .scene_parts import build, world_for


def srgb(value: int) -> float:
    x = value / 255.0
    return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def material(tint: str, group: str) -> Material:
    mat = bpy.data.materials.new(f"{group} #{tint}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    colors = [srgb(int(tint[i : i + 2], 16)) for i in (0, 2, 4)]
    shader.inputs["Base Color"].default_value = (*colors, 1)
    shader.inputs["Emission Color"].default_value = (*colors, 1)
    shader.inputs["Emission Strength"].default_value = 0.12
    shader.inputs["Roughness"].default_value = 0.53
    if tint in {
        "aab2b1",
        "a3acac",
        "6a7880",
        "758387",
        "c5cecc",
        "bfc6c5",
        "b8a370",
        "937c52",
    }:
        shader.inputs["Metallic"].default_value = 0.58
        shader.inputs["Roughness"].default_value = 0.34
    if group == "Open tubs":
        shader.inputs["Roughness"].default_value = 0.31

    if group == "Builder scale":
        shader.inputs["Emission Strength"].default_value = 0.25
        shader.inputs["Roughness"].default_value = 0.74
        return mat

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 65 if group == "Open tubs" else 28
    noise.inputs["Detail"].default_value = 2.3
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05 if group == "Open tubs" else 0.13
    bump.inputs["Distance"].default_value = 0.005
    mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    mat.node_tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return mat


def mesh_surfaces(s: Surfaces) -> None:
    groups = defaultdict(list)
    for points, color, name in s.faces:
        groups[name].append((points, color))

    for name, rows in sorted(groups.items()):
        verts, faces = [], []
        seen, colors = {}, {}
        for points, color in rows:
            face = []
            for point in points:
                position = tuple(round(float(v), 8) for v in point)
                if position not in seen:
                    seen[position] = len(verts)
                    verts.append(position)
                face.append(seen[position])
            faces.append(face)
            colors.setdefault(color, len(colors))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        for tint in colors:
            mesh.materials.append(material(tint, name))
        for poly, (_, tint) in zip(mesh.polygons, rows, strict=True):
            poly.material_index = colors[tint]


def dress(scene: Surfaces, limits: Record) -> None:
    scene.section = "Hall furnishings"
    outer = limits["outer"]
    stop = min(outer - 0.31, 1.76)
    scene.box(0.32, stop, -0.831, -0.755, 1.562, 1.671, "8d7962")
    scene.box(0.30, stop + 0.02, -0.998, -0.790, 1.668, 1.718, "ad8d6e")
    for x in (0.50, 0.75, 1.00, 1.25, 1.50):
        scene.tube((x, -0.831, 1.615), (x, -0.895, 1.598), 0.013, "9d8463")
    scene.box(0.41, 0.68, -0.961, -0.823, 1.718, 1.743, "7b8f82")
    scene.box(0.421, 0.669, -0.960, -0.821, 1.743, 1.775, "8a9c8a")
    scene.box(0.78, 1.04, -0.955, -0.824, 1.719, 1.745, "a89372")
    scene.box(0.78, 1.035, -0.952, -0.826, 1.745, 1.773, "b2a181")
    scene.cylinder(
        (1.38, -0.886, 1.81), 0.065, 0.18, "a47558", rim_radius=0.079, sides=28
    )
    for i in range(11):
        scene.cylinder(
            (1.38, -0.886, 1.736 + i * 0.014),
            0.071 + i * 0.0006,
            0.006,
            "a98162",
            sides=28,
        )
    scene.box(0.12, stop + 0.01, -1.57, -1.22, 0.001, 0.016, "747a68")
    for i in range(18):
        x = 0.145 + i * 0.079
        scene.box(
            x, x + 0.037, -1.54, -1.25, 0.0161, 0.018, ("959177", "88856d")[i % 2]
        )

    scene.section = "Cleaning-room items"
    scene.box(-0.64, -0.22, 1.95, 2.062, 0.04, 0.63, "9d8b71")
    scene.box(-0.67, -0.18, 1.928, 2.06, 0.63, 0.676, "b99c7c")
    scene.cylinder((-0.48, 1.99, 0.755), 0.043, 0.159, "a7a893", rim_radius=0.041)
    scene.cylinder((-0.48, 1.99, 0.838), 0.020, 0.025, "88715b")
    scene.box(outer + 0.15, outer + 0.54, 1.95, 2.063, 0.055, 0.65, "8d8972")
    scene.box(outer + 0.12, outer + 0.58, 1.928, 2.07, 0.65, 0.687, "a59072")
    scene.box(outer + 0.26, outer + 0.42, 1.94, 2.05, 0.688, 0.735, "ae9a7b")


def aim(xyz: Point, target: Point, size: float, watts: float) -> None:
    source = area(xyz, size, watts)
    source.rotation_euler = (
        (Vector(target) - source.location).to_track_quat("-Z", "Y").to_euler()
    )
    source.data.color = (0.96, 0.98, 1.0)


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError(
            "The cabinet render expects the approved shared metric geometry."
        )

    def prepare(capture: Capture) -> Scene:
        active = world_for(state(capture.variant, capture.view.id))
        role = ROLE[capture.view.id % 10]
        scene = bg.scene()
        width = (
            round(preset.width * 816 / 1060)
            if role in {"front", "rear"}
            else preset.width
        )
        bg.configure_render(scene, width, preset.height, preset.threads, preset.samples)
        scene.view_settings.exposure = 0.25
        scene.cycles.seed = 77
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.world.use_nodes = True
        sky = scene.world.node_tree.nodes.get("Background")
        sky.inputs["Color"].default_value = (0.75, 0.76, 0.70, 1)
        sky.inputs["Strength"].default_value = 0.4
        surfaces = build(active)
        if preset.background_clutter or request.extra_clutter:
            dress(surfaces, active)
        mesh_surfaces(surfaces)
        d = active["outer"]
        aim((-0.73, -0.42, 2.22), (0.28, 0.36, 0.90), 1.4, 106)
        aim((d + 0.76, -0.44, 2.24), (d - 0.4, 0.24, 0.91), 1.4, 105)
        aim((-0.71, 1.80, 2.18), (0.39, 1.49, 0.66), 1.1, 98)
        aim((d + 0.72, 1.72, 2.16), (d - 0.34, 1.53, 0.64), 1.0, 97)
        aim((d * 0.50, -2.62, 2.19), (d * 0.50, -0.65, 0.93), 2.1, 155)
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24.0
        bpy.context.view_layer.update()
        role = capture.view.id % 10
        world = state(capture.variant, capture.view.id)
        active = world_for(world)
        width, height = scene.render.resolution_x, scene.render.resolution_y
        d = active["outer"]
        first = Vector((active["front"], 0, plan["eye_heights"]["front"]))
        second = Vector((d - active["rear"], 0, plan["eye_heights"]["rear"]))
        chord = second - first
        direction = chord.normalized()
        geom = bpy.context.evaluated_depsgraph_get()
        obstructed, _, _, _, obj, _ = scene.ray_cast(
            geom, first + direction * 0.001, direction, distance=chord.length - 0.002
        )
        if obstructed:
            raise ValueError(f"Cord ray unexpectedly hits {obj.name} in {world}.")

        if role == 1:
            edge = active["front"]
            h = plan["eye_heights"]["front"]
            points = {
                "recess_zero": (0.008, 0.35, 0.205),
                "depth_end": (edge - 0.01, 0.35, 0.205),
                "eye_center": (edge, 0, h),
                "height_pointer": (edge - 0.080, 0.323, h),
            }
        elif role == 5:
            edge = d - active["rear"]
            h = plan["eye_heights"]["rear"]
            points = {
                "recess_zero": (d - 0.008, 0.35, 0.205),
                "depth_end": (edge + 0.01, 0.35, 0.205),
                "eye_center": (edge, 0, h),
                "height_pointer": (edge + 0.080, 0.324, h),
            }
        elif role == 3:
            points = {
                "outer_zero": (0.015, -0.831, 0.410),
                "outer_end": (d - 0.016, -0.831, 0.410),
            }
        else:
            points = {}

        def project(mark: Point) -> list[float]:
            v = world_to_camera_view(scene, camera, Vector(mark))
            return [round(v.x * width, 3), round((1 - v.y) * height, 3)]

        return {
            "world": world,
            "role": role,
            "device": scene.cycles.device,
            "pixel_size": [width, height],
            "marks": {k: project(v) for k, v in points.items()},
            "cord_ray_clear": True,
            "chord_metres": chord.length,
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
