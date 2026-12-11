"""CPU Cycles garden photographs and walkability capture ledger."""

from collections import defaultdict
from math import radians, tan
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion, Vector

from spatial_benchmark.blender import geometry as bg
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import BORDERS, camera, geometry, population, removed
from .mesh import Point, Surfaces
from .scene_parts import build, plant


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
    shader.inputs["Emission Strength"].default_value = 0.07
    shader.inputs["Roughness"].default_value = 0.53
    if group.endswith(" pin"):
        shader.inputs["Metallic"].default_value = 0.30
        shader.inputs["Emission Strength"].default_value = 0.22
        shader.inputs["Roughness"].default_value = 0.34
    if group == "Greenhouse":
        shader.inputs["Roughness"].default_value = 0.31

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 78 if group == "Paving" else 29
    noise.inputs["Detail"].default_value = 2.3
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12 if group == "Paving" else 0.08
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


def surround(s: Surfaces, dressed: bool) -> None:
    s.section = "Surrounding soil and turf"
    for x0, x1, y0, y1 in (
        (-19, -6.8, -16, 19),
        (6.16, 18, -16, 19),
        (-6.81, 6.17, -16, -4.43),
        (-6.81, 6.17, 4.45, 19),
    ):
        s.box(x0, x1, y0, y1, -0.57, -0.087, "999e72")
    if not dressed:
        return
    s.section = "Garden boundaries and ordinary supplies"
    for i in range(58):
        x = -6.93 + i * 0.241
        z = 1.21 + (i % 5) * 0.017
        s.box(
            x,
            x + 0.226,
            4.43,
            4.49,
            -0.084,
            z,
            ("a49575", "aa9a7b", "9e9073", "ad9e80")[i % 4],
        )
    for z in (0.32, 0.88):
        s.box(-6.93, 7.05, 4.406, 4.438, z, z + 0.087, "a18c6d")

    for i in range(27):
        x = -6.59 + i * 0.47
        plant(s, x, 3.996 + (i % 3) * 0.073, -0.086, 0.168 + (i % 6) * 0.039, i)
    for i in range(12):
        x = 4.57 + (i % 4) * 0.215
        y = 3.18 + (i // 4) * 0.243
        plant(s, x, y, -0.084, 0.205 + (i % 3) * 0.043, 25 + i)
    for x, y, tint in (
        (-5.35, 0.89, "9e795d"),
        (4.07, 0.35, "a87a56"),
        (4.76, -3.22, "a27958"),
    ):
        s.cylinder((x, y, 0.081), 0.13, 0.32, tint, rim_radius=0.153, sides=24)
        s.cylinder((x, y, 0.247), 0.124, 0.018, "6a654a", sides=24)
        plant(s, x, y, 0.252, 0.154, 12)
    s.box(-5.61, -5.31, -1.15, -0.95, -0.086, 0.12, "757d68")
    s.cylinder((-5.54, -1.00, 0.112), 0.101, 0.156, "6f8b7d", rim_radius=0.107)
    s.tube((-5.53, -0.99, 0.166), (-5.36, -0.91, 0.263), 0.023, "738c7f")
    s.cylinder((-5.48, -1.04, 0.31), 0.088, 0.115, "aca089", rim_radius=0.098)


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("The program needs the checked garden layout.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 80
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.14
        scene.world.use_nodes = True
        world = scene.world.node_tree.nodes.get("Background")
        world.inputs["Color"].default_value = (0.79, 0.83, 0.91, 1)
        world.inputs["Strength"].default_value = 0.55
        world.name = "Open garden sky"
        bpy.ops.object.light_add(type="SUN", rotation=(0.37, -0.45, 0.51))
        sun = bpy.context.object
        sun.data.energy = 1.25
        sun.data.angle = 0.39
        population_name = population(capture.variant, capture.view.id)
        shape = build(population_name)
        surround(shape, preset.background_clutter or request.extra_clutter)
        mesh_surfaces(shape)
        frame = camera(capture.view.id, population_name)
        lens = 12 / tan(radians(frame["vertical_fov"]) / 2)
        cam = bg.perspective(tuple(frame["position"]), tuple(frame["look_at"]), lens)
        cam.name = capture.view.name
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 24
        cam.data.clip_start = 0.019
        role = capture.view.id % 10
        if role == 4:
            cam.rotation_euler = (
                cam.rotation_euler.to_quaternion()
                @ Quaternion((0, 0, 1), radians(14.5))
            ).to_euler()
        if role in BORDERS:
            x0, y0, x1, y1 = BORDERS[role]
            scene.render.use_border = True
            scene.render.use_crop_to_border = True
            scene.render.border_min_x = x0 / 1060
            scene.render.border_max_x = x1 / 1060
            scene.render.border_min_y = 1 - y1 / 760
            scene.render.border_max_y = 1 - y0 / 760
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        state = population(capture.variant, capture.view.id)
        full_w, full_h = scene.render.resolution_x, scene.render.resolution_y
        x0, y0, x1, y1 = BORDERS.get(role, (0, 0, 1060, 760))
        width, height = (
            round((x1 - x0) * full_w / 1060),
            round((y1 - y0) * full_h / 760),
        )

        def mark(p: Point) -> list[float]:
            projected = world_to_camera_view(scene, cam, Vector(p))
            return [
                round((projected.x - x0 / 1060) * full_w, 3),
                round(((1 - projected.y) - y0 / 760) * full_h, 3),
            ]

        witnesses = {}
        if role == 1:
            witnesses = {
                "shed_apron": (-4.9, 0, 0.022),
                "arbor_apron": (-1.59, 3.18, 0.022),
                "herbs_apron": (-1.55, -2.13, 0.022),
            }
        if role == 2:
            from .layout import local

            board = plan["boards"][removed(state)]
            witnesses = {
                "bracket": local(board, 0.232, 0.151, -0.096),
                "split": local(board, -0.18, 0.152, -0.079),
            }
        if role == 4:
            witnesses = {
                "main_fascia": (0.232, 1.819, -0.094),
                "herb_fascia": (-2.158, -1.801, -0.094),
            }
        if role == 6:
            witnesses = {
                "stub_tip": (0.89, -0.49, 0.022),
                "east_edge": (1.40, -0.49, 0.022),
                "gap_floor": (1.13, -0.48, -0.09),
            }
        deps = bpy.context.evaluated_depsgraph_get()
        geom = {}
        for key, point in witnesses.items():
            delta = Vector(point) - cam.location
            hit, _, _, _, obj, _ = scene.ray_cast(
                deps, cam.location, delta.normalized(), distance=delta.length + 0.013
            )
            geom[key] = obj.name if hit else None

        return {
            "role": role,
            "world": state,
            "removed": removed(state),
            "device": scene.cycles.device,
            "pixel_size": [width, height],
            "marks": {k: mark(v) for k, v in witnesses.items()},
            "visible_mesh": geom,
        }

    def finish(_root: Path, results: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": result.capture.variant,
                    "view": result.capture.view.id,
                    "path": result.capture.relative_path.as_posix(),
                    "sha256": result.sha256,
                    "camera": result.camera,
                    "findings": result.findings,
                }
                for result in results
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
