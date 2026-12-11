"""Native CPU captures of the fresh counter impressions and service opening."""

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

from .layout import (
    BORDERS,
    GEOMETRY,
    cutout,
    geometry,
    mark_centers,
    population,
    tipped,
)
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
    if section.startswith("Flush service cap") or section.startswith("Sink bowl"):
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
    s.section = "Coffee tins, open shelf, linen and drain rack"
    s.box(-2.13, 3.21, -2.60, 0.765, 3.12, 3.25, "e4dac6")
    s.box(-0.46, 0.43, 0.433, 0.604, 1.571, 1.614, "b28d66")
    for x, r, h, body in (
        (-0.348, 0.071, 0.145, "b4aaa2"),
        (-0.169, 0.065, 0.122, "979c8d"),
        (0.17, 0.070, 0.153, "cdc1ae"),
    ):
        s.cylinder((x, 0.505, 1.614 + h * 0.5), r, h, body, sides=30)
        s.cylinder((x, 0.505, 1.614 + h + 0.012), r + 0.004, 0.018, "a08d73", sides=30)
    s.box(1.510, 1.606, -0.336, 0.352, 0.963, 0.997, "938b73")
    for i in range(10):
        y = -0.291 + 0.062 * i
        s.tube((1.515, y, 0.992), (1.607, y, 0.992), 0.006, "a4a69b", sides=8)
    s.box(-1.951, -1.691, 0.377, 0.544, 0.964, 0.995, "a9ad93")
    s.box(-1.946, -1.703, 0.387, 0.527, 0.996, 1.016, "bbc0ab")
    s.box(2.61, 3.04, 0.469, 0.583, 1.51, 1.537, "bd9b74")


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("Use the reviewed tipped and restored coffee riser.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 86
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.67
        scene.world.use_nodes = True
        env = scene.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.82, 0.86, 0.91, 1)
        env.inputs["Strength"].default_value = 0.43
        area((0.18, -0.82, 2.61), 1.58, 138)
        area((-1.51, -1.51, 2.22), 1.05, 78)
        area((2.19, -0.29, 2.45), 1.45, 96)
        geometry_state = plan["worlds"][population(capture.variant, capture.view.id)]
        shape = build(geometry_state)
        if preset.background_clutter or request.extra_clutter:
            dress(shape)
        mesh_surfaces(shape)

        role = capture.view.id % 10
        v = capture.view
        camera = bg.perspective(v.eye, v.look_at, v.lens_mm)
        camera.name = v.name
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        camera.data.clip_start = 0.031
        if role != 2:
            camera.data.type = "ORTHO"
            camera.rotation_euler = (0, 0, 0)
            camera.data.ortho_scale = 760 / (544 if role == 1 else 610)
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1060, x1 / 1060
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 760,
            1 - y0 / 760,
        )
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        id = population(capture.variant, capture.view.id)
        variant = plan["worlds"][id]
        landmarks: dict[str, Point] = {}
        clear = None
        deps = bpy.context.evaluated_depsgraph_get()
        if role in (1, 3):
            center = (
                plan["seat_center"] if role == 1 else plan["nearby_fixture"]["center"]
            )
            turn = (
                variant["imprint_degrees"]
                if role == 1
                else plan["nearby_fixture"]["degrees"]
            )
            for i, (x, y) in enumerate(mark_centers(center, turn), start=1):
                landmarks[f"imprint_{i}"] = (x + 0.045, y, 0.9638)
            if role == 1:
                landmarks["sink_rim"] = (0.674, 0.288, 0.982)
                for key, cap in plan["caps"].items():
                    x, y = (center[i] + cap["center"][i] for i in range(2))
                    rad = cap["radius"]
                    landmarks[f"cap_{key}"] = (x, y, 0.979)
                    landmarks[f"left_{key}"] = (x - rad + 0.003, y, 0.976)
                    landmarks[f"right_{key}"] = (x + rad - 0.003, y, 0.976)
        else:
            for i, (u, v) in enumerate(GEOMETRY["feet"], start=1):
                landmarks[f"foot_{i}"] = tipped(u, v, -0.159)
            x0, x1, y0, y1 = cutout(variant["panel_degrees"])
            landmarks.update(
                {
                    "opening_near_left": tipped(x0 - 0.004, y0 - 0.004, -0.104),
                    "opening_near_right": tipped(x1 + 0.004, y0 - 0.004, -0.104),
                    "opening_far_left": tipped(x0 - 0.004, y1 + 0.004, -0.104),
                    "opening_far_right": tipped(x1 + 0.004, y1 + 0.004, -0.104),
                }
            )
            start = Vector(tipped((x0 + x1) / 2, (y0 + y1) / 2, -0.166))
            hit, *_ = scene.ray_cast(deps, start, Vector((0, 1, 0)), distance=0.331)
            clear = not hit

        x0, y0, x1, y1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        pixels, parts = {}, {}
        for key, point in landmarks.items():
            p = Vector(point)
            uv = world_to_camera_view(scene, camera, p)
            pixels[key] = [
                round((uv.x - x0 / 1060) * width, 3),
                round((1 - uv.y - y0 / 760) * height, 3),
            ]
            if role == 2:
                start = camera.location
                delta = p - start
                direction = delta.normalized()
                distance = delta.length + 0.011
            else:
                start = Vector((p.x, p.y, camera.location.z - 0.035))
                direction = Vector((0, 0, -1))
                distance = (p - start).length + 0.007
            hit, _, _, _, obj, _ = scene.ray_cast(
                deps, start, direction, distance=distance
            )
            parts[key] = obj.name if hit else None

        return {
            "case_world": id,
            "role": role,
            "device": scene.cycles.device,
            "imprint_degrees": variant["imprint_degrees"],
            "panel_degrees": variant["panel_degrees"],
            "opening_ray_clear": clear,
            "pixels": pixels,
            "visible_mesh": parts,
        }

    def finish(_root: Path, results: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": r.capture.variant,
                    "view": r.capture.view.id,
                    "path": r.capture.relative_path.as_posix(),
                    "sha256": r.sha256,
                    "camera": r.camera,
                    "findings": r.findings,
                }
                for r in results
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
