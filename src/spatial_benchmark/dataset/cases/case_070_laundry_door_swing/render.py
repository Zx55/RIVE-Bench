"""CPU Cycles photographs of the two service rooms and hall."""

from collections import defaultdict
from mathutils import Vector
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view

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

from .layout import geometry
from .scene_parts import Point, Scene as Surfaces, door_point, scene_for


def channel(component: str) -> float:
    x = int(component, 16) / 255
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def material(tint: str, section: str) -> Material:
    name = f"{section} #{tint}"
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    links = m.node_tree.links
    shader = nodes.get("Principled BSDF")
    color = tuple(channel(tint[i : i + 2]) for i in (0, 2, 4))
    m.diffuse_color = (*color, 1)
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = (
        0.12
        if section in {"Plaster walls", "Laundry doorway", "Linen doorway"}
        else 0.025
    )
    shader.inputs["Roughness"].default_value = 0.55

    if tint in {"9b845e", "927958", "aa9169"}:
        shader.inputs["Metallic"].default_value = 0.72
        shader.inputs["Roughness"].default_value = 0.32
        return m
    if tint in {"a4c3c1", "b4cbc4", "96b5b3", "d2ded0", "8fa59c", "728585", "56696d"}:
        shader.inputs["Roughness"].default_value = 0.20
        shader.inputs["Coat Weight"].default_value = 0.25
        shader.inputs["IOR"].default_value = 1.43
        return m

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 19
    noise.inputs["Detail"].default_value = 2.3
    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    scale = (13, 0.17, 4) if section in {"Oak floor", "Oak stool"} else (2.0, 2.0, 2.0)
    mapping.inputs[1].default_value = scale
    links.new(coords.outputs["Object"], mapping.inputs[0])
    links.new(mapping.outputs[0], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    contrast = 0.18 if section in {"Oak floor", "Oak stool", "Wicker hamper"} else 0.044
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (*(v * (1 - contrast) for v in color), 1)
    ramp.color_ramp.elements[1].position = 0.79
    ramp.color_ramp.elements[1].color = (
        *(min(1, v * (1 + contrast)) for v in color),
        1,
    )
    links.new(noise.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18 if section == "Oak floor" else 0.09
    bump.inputs["Distance"].default_value = 0.014 if section == "Oak floor" else 0.007
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    return m


def mesh_groups(surfaces: Surfaces) -> None:
    groups: dict[str, list[tuple[list[Point], str]]] = defaultdict(list)
    for points, color, name in surfaces.faces:
        groups[name].append((points, color))

    for name, rows in sorted(groups.items()):
        verts = []
        faces = []
        dedup = {}
        colors: dict[str, int] = {}
        for points, color in rows:
            corners = []
            for point in points:
                point = tuple(round(float(coord), 8) for coord in point)
                index = dedup.setdefault(point, len(dedup))
                if index == len(verts):
                    verts.append(point)
                corners.append(index)
            faces.append(corners)
            colors.setdefault(color, len(colors))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        for color in colors:
            mesh.materials.append(material(color, name))
        for polygon, (_, color) in zip(mesh.polygons, rows, strict=True):
            polygon.material_index = colors[color]


def dress(s: Surfaces, state: str) -> None:
    s.section = "Household belongings"
    s.box(-0.31, 0.46, -0.22, -0.065, 1.12, 1.16, "a78b70")
    s.box(-0.29, 0.43, -0.072, -0.061, 0.98, 1.13, "ad9378")
    s.cylinder((-0.15, -0.145, 1.225), 0.048, 0.13, "786d63", rim_radius=0.060)
    s.cylinder((-0.005, -0.145, 1.197), 0.045, 0.074, "858e79", rim_radius=0.048)
    s.box(0.16, 0.35, -0.195, -0.113, 1.16, 1.184, "735d49")
    s.box(0.18, 0.34, -0.195, -0.118, 1.184, 1.209, "987a60")
    s.box(-0.23, 0.39, -0.042, -0.023, 1.54, 1.94, "81664c")
    s.box(-0.205, 0.366, -0.043, -0.042, 1.565, 1.916, "dbd0b6")
    s.box(-0.15, 0.31, -0.044, -0.043, 1.61, 1.865, "afaa92")
    for shift in (0.0, 2.5):
        s.box(-3.10 + shift, -2.38 + shift, 1.54, 1.88, 1.38, 1.418, "9b8167")
        s.cylinder(
            (-2.78 + shift, 1.74, 1.511), 0.047, 0.183, "9d886f", rim_radius=0.039
        )
        s.cylinder((-2.78 + shift, 1.74, 1.613), 0.028, 0.021, "d3d2be")
        s.box(-2.64 + shift, -2.49 + shift, 1.64, 1.81, 1.418, 1.469, "bcb0a3")
        s.box(-2.635 + shift, -2.495 + shift, 1.646, 1.809, 1.47, 1.499, "a7aa9b")
    s.section = "Household items on washer"
    moved = 2.5 if state == "rooms" else 0
    s.box(-2.83 + moved, -2.55 + moved, 0.78, 1.02, 0.935, 0.966, "91a08e")
    s.box(-2.825 + moved, -2.555 + moved, 0.782, 1.015, 0.967, 0.993, "8e9a88")
    s.cylinder((-2.71 + moved, 1.22, 1.028), 0.054, 0.187, "ad9272", rim_radius=0.046)
    s.cylinder((-2.71 + moved, 1.22, 1.127), 0.025, 0.029, "afa899")
    s.section = "Runner and entrance objects"
    s.box(-2.71, 0.54, -3.03, -2.19, 0, 0.014, "756f61")
    for i in range(31):
        x = -2.68 + i * 0.103
        s.box(
            x,
            x + 0.030,
            -3.005,
            -2.212,
            0.0141,
            0.015,
            ("98856a", "8a7b63", "a28e72")[i % 3],
        )
    for y in (-3.02, -2.21):
        s.box(-2.67, 0.49, y, y + 0.022, 0.015, 0.017, "5f6152")


def light(xyz: Point, target: Point, size: float, energy: float, name: str) -> None:
    emitter = area(xyz, size, energy)
    emitter.name = name
    emitter.rotation_euler = (
        (Vector(target) - emitter.location).to_track_quat("-Z", "Y").to_euler()
    )
    emitter.data.color = (1.0, 0.93, 0.84) if "Room" in name else (0.89, 0.94, 1.0)


def state_name(capture: Capture) -> str:
    if capture.view.id > 10:
        return "rooms"
    return "clear_stool" if capture.variant == "twin" else "base"


def ray_object(scene: Scene, camera: Object, point: Point) -> str | None:
    delta = Vector(point) - camera.location
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        camera.location,
        delta.normalized(),
        distance=delta.length + 0.01,
    )
    return obj.name if hit else None


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("The render must use the measured paired doorway layout.")

    def prepare(capture: Capture) -> Scene:
        scene = bg.scene()
        bg.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.seed = 71
        scene.cycles.use_light_tree = False
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.07
        scene.world.use_nodes = True
        sky = scene.world.node_tree.nodes.get("Background")
        sky.inputs["Color"].default_value = (0.68, 0.75, 0.87, 1)
        sky.inputs["Strength"].default_value = 0.36

        state = state_name(capture)
        s = scene_for(plan, state)
        if preset.background_clutter or request.extra_clutter:
            dress(s, state)
        mesh_groups(s)
        light((-1.3, -2.33, 2.63), (-0.9, -0.15, 0.65), 2.9, 330, "Hall window fill")
        light((2.7, -2.13, 2.68), (0.92, -0.24, 0.80), 1.65, 166, "Hall bounce")
        for x in (-1.94, 0.56):
            light((x, 1.57, 2.45), (x - 0.20, 0.66, 0.61), 1.07, 96, "Room ceiling")
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24.0
        w, h = scene.render.resolution_x, scene.render.resolution_y

        def px(p: Point) -> list[float]:
            projection = world_to_camera_view(scene, camera, Vector(p))
            return [round(projection.x * w, 3), round((1 - projection.y) * h, 3)]

        role = capture.view.id % 10
        world = state_name(capture)
        doors = plan["doors"]
        points = {}
        if role == 1:
            room = "linen" if world == "rooms" else "laundry"
            shift = 2.5 if world == "rooms" else 0.0
            points = {
                "washer_window": (-2.217 + shift, 0.983, 0.427),
                "upper_panel": door_point(doors[room], 0.48, 0, 1.53),
                "threshold": (doors[room]["hinge"][0] + 0.48, -0.018, 0.016),
            }
        elif role == 3:
            for name, door in doors.items():
                x, y = door["hinge"]
                points[f"{name}_hinge"] = (x, y, 0.25)
                points[f"{name}_hinge_floor"] = (x, y, 0)
                points[f"{name}_closed_end"] = (x + door["width"], y, 0.016)
                points[f"{name}_lower_tip"] = door_point(door, door["width"], 0, 0.033)
                points[f"{name}_upper_panel"] = door_point(door, 0.48, 0, 1.53)
            for name, obj in plan["furniture"].items():
                axis = (
                    plan["control_stool_axis"]
                    if name == "oak_stool" and world == "clear_stool"
                    else obj["axis"]
                )
                x, y = axis
                points[f"{name}_axis_floor"] = (x, y, 0)
                points[f"{name}_witness"] = (
                    x,
                    y,
                    {"oak_stool": 0.478, "wicker_hamper": 0.593, "coat_stand": 0.091}[
                        name
                    ],
                )
        elif role == 2:
            x, y = plan["furniture"]["wicker_hamper"]["axis"]
            points = {
                "hamper_lid": (x, y, 0.592),
                "lower_panel": door_point(doors["linen"], 0.70, 0, 0.51),
                "upper_panel_bottom": door_point(doors["linen"], 0.48, 0, 1.12),
            }
        return {
            "role": role,
            "world": world,
            "device": scene.cycles.device,
            "pixel_size": [w, h],
            "projections": {name: px(point) for name, point in points.items()},
            "rays": {
                name: ray_object(scene, camera, point) for name, point in points.items()
            },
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
