"""Generate the checked native Blender captures using CPU Cycles."""

from collections import defaultdict
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene as BlenderScene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .mesh import RGB, Scene, Surface, Vec3
from .model import BRONZE, FASTENER, PAIRS, PINE, RED, STEEL, TEAL, fixture


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Sightbank material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.66
    if rgb in {STEEL, BRONZE, FASTENER}:
        shader.inputs["Metallic"].default_value = 0.33
        shader.inputs["Roughness"].default_value = 0.42
    if rgb in {RED, TEAL, FASTENER} or rgb in PAIRS.values():
        shader.inputs["Roughness"].default_value = 0.70
        shader.inputs["Emission Color"].default_value = (*linear, 1)
        shader.inputs["Emission Strength"].default_value = 0.17
        mat.cycles.emission_sampling = "NONE"

    coords = tree.nodes.new("ShaderNodeTexCoord")
    factors = tree.nodes.new("ShaderNodeVectorMath")
    factors.operation = "MULTIPLY"
    factors.inputs[1].default_value = (3.3, 38, 17) if rgb == PINE else (8, 8, 8)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5
    noise.inputs["Detail"].default_value = 2.6
    tone = tree.nodes.new("ShaderNodeValToRGB")
    amplitude = 0.27 if rgb == PINE else (0.17 if min(rgb) > 105 else 0.10)
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.011 if rgb == PINE else 0.005
    tree.links.new(coords.outputs["Object"], factors.inputs[0])
    tree.links.new(factors.outputs[0], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], tone.inputs["Fac"])
    tree.links.new(tone.outputs[0], shader.inputs["Base Color"])
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def direct_only(obj: Object) -> None:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def put_meshes(scene: Scene) -> None:
    batches: dict[tuple[RGB, bool], list[Surface]] = defaultdict(list)
    for item in scene.surfaces:
        batches[(item.color, item.stable)].append(item)
    for (color, stable), batch in batches.items():
        vertices, faces, rounded = [], [], []
        for item in batch:
            start = len(vertices)
            vertices.extend(item.vertices)
            for index, polygon in enumerate(item.polygons):
                faces.append(tuple(start + n for n in polygon))
                rounded.append(item.smooth and index >= 2)
        name = f"Sightbank {color}"
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        for polygon, smooth in zip(mesh.polygons, rounded, strict=True):
            polygon.use_smooth = smooth
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        mesh.materials.append(swatch(color))
        if not stable:
            direct_only(obj)


def font_label(label: str, xyz: Vec3, white: Material) -> None:
    curve = bpy.data.curves.new(f"Stamp {label}", "FONT")
    curve.body = label
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = 0.156 if len(label) == 1 else 0.137
    obj = bpy.data.objects.new(f"Anchor mark {label}", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    curve.materials.append(white)
    direct_only(obj)


def light(xyz: Vec3, look: Vec3, dim: float, power: float) -> None:
    obj = area(xyz, dim, power)
    obj.rotation_euler = (
        (Vector(look) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def witnesses(world: Record, role: int) -> dict[str, Vec3]:
    floor = world["floor_grid"]
    a, b = floor["zero"]
    pitch = floor["pitch"]
    points = {
        f"grout:{u}:{v}": (a + u * pitch, b + v * pitch, 0)
        for u in range(-17, 20)
        for v in range(-14, 23)
    }

    def endpoint(key: str, x: float, y: float, z: float) -> None:
        points[key] = (x, y, z)
        points[f"{key}:foot"] = (x, y, 0.014)
        points[f"{key}:cap"] = (x, y, z + 0.168)
        for horizontal in (-1, 1):
            for depth in (-1, 1):
                points[f"{key}:rivet:{horizontal}:{depth}"] = (
                    x + horizontal * 0.148,
                    y + depth * 0.122,
                    0.019,
                )
        for tick in range(1, int((z + 0.13) * 2) + 1):
            for face, (dx, dy) in enumerate(
                ((0, -0.045), (0, 0.045), (0.043, 0), (-0.043, 0))
            ):
                points[f"{key}:band:{tick}:{face}"] = (x + dx, y + dy, tick / 2)

    if role in (1, 2):
        name = "red" if role == 1 else "blue"
        s = world["stripes"][name]
        for layer, ((lo, hi), (coordinate, z)) in enumerate(
            zip(s["extents"], s["planes"], strict=True)
        ):
            for k, tangent in enumerate((lo, hi)):
                x, y = (tangent, coordinate) if role == 1 else (coordinate, tangent)
                endpoint(f"{name}:{layer}:{k}", x, y, z)
    elif role == 3:
        x, y = world["height_stand"]
        points["notch"] = (x + 0.142, y - 0.065, world["height"])
        for index in range(1, 6):
            points[f"gauge:{index}"] = (x + 0.086, y, index * 0.5)
        for edge, dy in enumerate((0.16, 0.66)):
            points[f"square:{edge}:foot"] = (x + 0.016, y + dy, 0.0)
            points[f"square:{edge}:top"] = (x + 0.016, y + dy, 0.5)
            points[f"square:{edge}:run"] = (x + 0.5, y + dy, 0.024)
    else:
        for label in "AB" if role == 4 else "CD":
            pair = world["pairs"][label]
            x0, x1, yf, zf = pair["front"]
            x2, x3, yb, z2, z3 = pair["back"]
            for key, x, y, z in (
                ("near:0", x0, yf, zf),
                ("near:1", x1, yf, zf),
                ("far:0", x2, yb, z2),
                ("far:1", x3, yb, z3),
            ):
                endpoint(f"{label}:{key}", x, y, z)
    return points


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: Record = {}

    def prepare(capture: Capture) -> BlenderScene:
        number = capture.view.id
        role = number % 10
        key = "base" if number < 100 else f"{(number - 100) // 10:02d}"
        world = layout["worlds"][key]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.35
        scene.render.image_settings.color_mode = "RGB"
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes["Background"]
        background.inputs["Color"].default_value = (0.56, 0.63, 0.70, 1)
        background.inputs["Strength"].default_value = 0.40
        light((-3.6, -1.0, 8.6), (0, 2, 0), 7.2, 1800)
        light((3.8, 7.2, 8.4), (0, 5, 0.6), 7.0, 1500)
        light((7.3, -2.4, 5.7), (4.6, 0.0, 1.0), 4.0, 560)
        light((6.8, -6.2, 4.8), (5.7, -4.6, 1.2), 3.6, 850)
        volumes, labels = fixture(
            world, request.extra_clutter or preset.background_clutter
        )
        put_meshes(volumes)
        white = swatch((230, 226, 205))
        for tag, xyz in labels.values():
            font_label(tag, xyz, white)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        camera.data.clip_start = 0.02
        active.clear()
        active.update(role=role, state=key, cpu_cycles=scene.cycles.device == "CPU")
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        w, h = scene.render.resolution_x, scene.render.resolution_y
        projected = {}
        for label, xyz in witnesses(
            layout["worlds"][active["state"]], active["role"]
        ).items():
            p = world_to_camera_view(scene, camera, Vector(xyz))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                projected[label] = [round(p.x * w, 4), round((1 - p.y) * h, 4)]
        return active | {
            "size_px": [w, h],
            "renderer_audit_witness_projection_px": projected,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "path": str(row.capture.relative_path),
                    "sha256": row.sha256,
                    **row.findings,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
