"""Fixed-axis, CPU-rendered cabinet photographs and an evidence capture receipt."""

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

from .layout import ROLE, geometry, population
from .mesh import Point, Surfaces
from .scene_parts import build, slopes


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


def dress(s: Surfaces) -> None:
    s.section = "Built-in utility room"
    s.box(-0.82, -0.71, -0.95, 0.72, -0.006, 1.8, "c8c6b5")
    for i in range(10):
        for j in range(7):
            y = -0.94 + i * 0.165
            z = 0.51 + j * 0.168
            shade = ("c8cdbd", "c1c7b6", "c8cabb")[(i + j * 4) % 3]
            s.box(-0.719, -0.705, y + 0.002, y + 0.163, z + 0.002, z + 0.165, shade)
    s.box(-1.8, 3.5, 0.71, 0.79, 0.0, 1.8, "c4beac")
    s.box(-1.8, 3.5, -0.95, 0.79, 1.76, 1.85, "eae6d3")

    s.section = "Soap, rag and worktop objects"
    s.box(-0.669, -0.540, 0.29, 0.37, 1.092, 1.128, "94a99e")
    s.box(-0.657, -0.554, 0.301, 0.361, 1.128, 1.151, "a2b1a2")
    s.cylinder((0.51, 0.34, 1.176), 0.039, 0.165, "a9a487")
    s.cylinder((0.51, 0.34, 1.267), 0.021, 0.022, "9e8765")
    s.cylinder((3.12, 0.402, 0.864), 0.071, 0.133, "b08d6c", rim_radius=0.084, sides=24)
    s.cylinder((3.12, 0.402, 0.932), 0.069, 0.012, "6e5d46", sides=24)
    for i, (dx, dy, dz) in enumerate(
        (
            (0.10, -0.01, 0.13),
            (-0.06, 0.06, 0.17),
            (0.015, -0.10, 0.15),
            (0.03, 0.05, 0.23),
        )
    ):
        s.tube(
            (3.12, 0.402, 0.934),
            (3.12 + dx, 0.402 + dy, 0.934 + dz),
            0.008,
            "52705b",
            sides=9,
        )
        s.cylinder(
            (3.12 + dx, 0.402 + dy, 0.934 + dz),
            0.035,
            0.009,
            ("8fa583", "879b76")[i % 2],
            sides=14,
        )


def aimed_area(xyz: Point, target: Point, size: float, energy: float) -> None:
    source = area(xyz, size, energy)
    source.rotation_euler = (
        (Vector(target) - source.location).to_track_quat("-Z", "Y").to_euler()
    )
    source.data.color = (0.96, 0.98, 1.0)


def scene_for(state: str, request: RenderRequest, preset: RenderPreset) -> Scene:
    scene = bg.scene()
    bg.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.exposure = 0.12
    scene.cycles.seed = 74
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.use_light_tree = False
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.62, 0.71, 0.76, 1)
    background.inputs["Strength"].default_value = 0.38
    surfaces = build(state)
    if preset.background_clutter or request.extra_clutter:
        dress(surfaces)
    mesh_surfaces(surfaces)
    aimed_area((0.08, -1.07, 1.43), (0, 0, 0.57), 1.55, 78)
    aimed_area((1.12, -0.26, 1.40), (0.3, 0, 0.55), 1.04, 58)
    aimed_area((3.08, -0.42, 1.41), (2.57, 0.17, 0.83), 1.16, 66)
    aimed_area((0, -0.03, 0.42), (0.10, 0.08, 0.19), 0.54, 18)
    return scene


def ray_group(scene: Scene, camera: Object, label: Point, vertical: bool) -> str | None:
    q = Vector(label)
    direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    start = q - direction * ((q - camera.location).dot(direction) - 0.039)
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        start,
        direction,
        distance=(q - start).length + 0.008,
    )
    return obj.name if hit else None


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError(
            "The cabinet recipe needs the approved world and camera positions."
        )

    def prepare(capture: Capture) -> Scene:
        return scene_for(population(capture.variant, capture.view.id), request, preset)

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        index = capture.view.id % 10
        name = ROLE[index]
        config = plan["cameras"][name]
        state = population(capture.variant, capture.view.id)
        gx, gy, center = slopes(state)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = config["span"]
        camera.data.clip_start = 0.035
        if index == 4:
            camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        width, height = scene.render.resolution_x, scene.render.resolution_y
        landmarks = {}
        front_knob = (0.561, -0.360, 0.386)
        if index == 1:
            y = -0.255
            landmarks = {
                "left_edge": (-0.29, y, center + gx * (-0.29) + gy * (-0.25)),
                "right_edge": (0.29, y, center + gx * 0.29 + gy * (-0.25)),
                "level_front_rail": (0.13, -0.439, 0.548),
            }
        elif index == 3:
            x = 0.381
            landmarks = {
                "near_edge": (x, -0.205, center + gx * 0.35 + gy * (-0.205)),
                "far_edge": (x, 0.205, center + gx * 0.35 + gy * 0.205),
                "level_side_rail": (0.586, 0.10, 0.544),
                "front_knob": front_knob,
            }
        elif index == 4:
            landmarks = {
                "front_knob": front_knob,
                "plate_upper_left_post": (-0.35, 0.25, 0.278),
                "plate_upper_right_post": (0.35, 0.25, 0.278),
                "plate_lower_right_post": (0.35, -0.25, 0.278),
                "plate_lower_left_post": (-0.35, -0.25, 0.278),
            }
            for tub, definition in plan["tubs"].items():
                x, y = definition["center"]
                landmarks[f"{tub}_mouth_center"] = (x, y, 0.255)
        px = {}
        for key, mark in landmarks.items():
            v = world_to_camera_view(scene, camera, Vector(mark))
            px[key] = [round(v.x * width, 3), round((1 - v.y) * height, 3)]
        return {
            "role": index,
            "world": state,
            "camera_type": camera.data.type,
            "span": camera.data.ortho_scale,
            "device": scene.cycles.device,
            "pixel_size": [width, height],
            "marks": px,
            "witnesses": {
                key: ray_group(scene, camera, value, index == 4)
                for key, value in landmarks.items()
            },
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
