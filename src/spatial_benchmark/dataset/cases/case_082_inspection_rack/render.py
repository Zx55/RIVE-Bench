"""Native rack photographs and finite bundle visibility checks."""

from collections import defaultdict
from itertools import product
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

from .layout import BORDERS, PREP_X, SCALE, eye, geometry, population, pose, slots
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
    if section == "Tilted brass eye guide":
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
    s.section = "Workshop framing, bins and paper stock"
    s.box(-3.63, 3.64, -2.127, 3.50, 2.78, 2.89, "e0d8c4")
    s.box(-3.49, 3.50, 3.391, 3.423, 1.16, 1.235, "ae9e7f")
    s.box(-3.379, -2.713, 2.736, 3.337, 0.022, 0.702, "858f84")
    s.box(-3.40, -2.69, 2.717, 3.357, 0.687, 0.721, "a9987b")
    for i in range(3):
        z = 0.725 + i * 0.038
        s.box(
            -3.29, -2.88, 2.905, 3.252, z, z + 0.034, ("b1ac96", "d2c3a1", "979d8e")[i]
        )
    for x, y, h, r in (
        (-1.65, 0.97, 0.321, 0.15),
        (1.37, 1.52, 0.249, 0.12),
        (3.34, 1.98, 0.313, 0.118),
    ):
        s.cylinder((x, y, h * 0.5), r, h, "a69b80", rim_radius=r + 0.016, sides=30)
        s.cylinder((x, y, h + 0.005), r + 0.009, 0.012, "b3a78c", sides=28)


def first_after_removal(
    scene: Scene, deps, origin: Vector, target: Vector, removed: str
) -> str | None:
    unit = (target - origin).normalized()
    for _ in range(6):
        found, where, _, _, obj, _ = scene.ray_cast(
            deps, origin, unit, distance=(target - origin).length - 0.0004
        )
        if not found:
            return None
        if obj.name != removed:
            return obj.name
        origin = where + unit * 0.0006
    return "front screen trace limit"


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError(
            "Use the three fixed rails, prepared screens and brass eye geometry."
        )

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.seed = 98
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.use_light_tree = False
        scene.view_settings.exposure = -0.55
        scene.world.use_nodes = True
        env = scene.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.83, 0.86, 0.92, 1)
        env.inputs["Strength"].default_value = 0.43
        area((-0.56, -1.30, 2.61), 1.61, 165)
        area((2.29, -0.92, 2.60), 1.51, 121)
        area((-0.47, 2.65, 2.53), 1.89, 148)
        role = capture.view.id % 10
        state = plan["worlds"][population(capture.variant, capture.view.id)]
        native = build(state, pose(role))
        if preset.background_clutter or request.extra_clutter:
            dress(native)
        mesh_surfaces(native)

        v = capture.view
        cam = bg.perspective(v.eye, v.look_at, v.lens_mm)
        cam.name = v.name
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.ortho_scale = 780 / SCALE[role]
        cam.data.clip_start = 0.022
        if role in (3, 4):
            cam.rotation_euler = (0, 0, 0)
        x0, y0, x1, y1 = BORDERS[role]
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0 / 1080, x1 / 1080
        scene.render.border_min_y, scene.render.border_max_y = (
            1 - y1 / 780,
            1 - y0 / 780,
        )
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        kind = population(capture.variant, capture.view.id)
        state = plan["worlds"][kind]
        landmarks: dict[str, Point] = {}
        if role in (1, 5):
            offset = 2.48 if role == 5 else 0
            landmarks = {
                "overlap": (offset - 0.60, 0.4, 1.465),
                "red_only": (offset - 0.716, 0.4, 1.420),
                "blue_only": (offset - 0.586, 0.4, 1.571),
                "stop": (offset - 0.848, -0.214, 1.676),
            }
        elif role == 2:
            landmarks = {
                "overlap": (0.582, 0.4, 1.482),
                "blue_only": (0.582, 0.4, 1.585),
                "green_only": (0.744, 0.82, 1.469),
                "stop": (0.873, -0.219, 1.678),
            }
        elif role == 3:
            for name, r in plan["screens"].items():
                shift = PREP_X[name]
                for j, x in enumerate(plan["datum_studs_x"]):
                    landmarks[f"{name}_pin_{j}"] = (
                        shift + x,
                        r["outer"][3] - 0.052 + 1.595,
                        0.851,
                    )
                for j, (a, b) in enumerate(slots(name, state)):
                    landmarks[f"{name}_left_{j}"] = (
                        shift + a - 0.003,
                        1.595 + 1.11,
                        0.845,
                    )
                    landmarks[f"{name}_right_{j}"] = (
                        shift + b + 0.003,
                        1.595 + 1.11,
                        0.845,
                    )
                    landmarks[f"{name}_open_{j}"] = (
                        shift + (a + b) * 0.5,
                        1.595 + 1.11,
                        0.81,
                    )
        else:
            ex, ey = eye(state)
            landmarks = {
                "eye_center": (ex, ey, plan["view_height"]),
                "eye_rim": (ex + 0.055, ey, plan["view_height"]),
                "left_stop": (-0.873, -0.192, 1.712),
                "right_stop": (0.874, -0.192, 1.712),
            }
            for j, y in enumerate(plan["rail_y"]):
                for i, x in enumerate(plan["datum_studs_x"]):
                    landmarks[f"rail_{j}_pin_{i}"] = (x, y - 0.037, 0.743)
            for letter, row in plan["dots"].items():
                landmarks[f"dot_{letter}"] = (
                    row["x"],
                    plan["back_y"],
                    plan["view_height"] + 0.018,
                )

        markers, objects = {}, {}
        deps = bpy.context.evaluated_depsgraph_get()
        rot = cam.matrix_world.to_quaternion()
        forward = rot @ Vector((0, 0, -1))
        x0, y0, x1, y1 = BORDERS[role]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        for key, p in landmarks.items():
            target = Vector(p)
            uv = world_to_camera_view(scene, cam, target)
            markers[key] = [
                round((uv.x - x0 / 1080) * width, 3),
                round((1 - uv.y - y0 / 780) * height, 3),
            ]
            local = cam.matrix_world.inverted() @ target
            origin = cam.matrix_world @ Vector((local.x, local.y, -cam.data.clip_start))
            hit, _, _, _, ob, _ = scene.ray_cast(
                deps, origin, forward, distance=(target - origin).length + 0.041
            )
            objects[key] = ob.name if hit else None
        rays = {}
        if role == 1:
            removed = state["order"][0] + " installed screen"
            origin = Vector((*eye(state), plan["view_height"]))
            r = plan["dot_radius"]
            for key, row in plan["dots"].items():
                rays[key] = [
                    first_after_removal(
                        scene,
                        deps,
                        origin,
                        Vector(
                            (
                                row["x"] + dx,
                                plan["back_y"] + dy,
                                plan["view_height"] + dz,
                            )
                        ),
                        removed,
                    )
                    for dx, dy, dz in product((-r, r), repeat=3)
                ]
        return {
            "role": role,
            "pose": pose(role),
            "world": kind,
            "device": scene.cycles.device,
            "order": state["order"],
            "edge_marks": markers,
            "visible_mesh": objects,
            "proxy_bundle": rays,
        }

    def finish(_root: Path, rows: list[RenderedCapture]) -> Record:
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
                for r in rows
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
