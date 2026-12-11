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

from .mesh import RGB, Scene, Surface
from .model import BRASS, INK, PIN_PAINT, TEAL, TRAIL, collar_eyepiece, model

BELL_COLORS = {
    (112, 76, 36),
    (225, 167, 81),
    (210, 145, 58),
    (195, 129, 54),
    (216, 156, 72),
    (198, 132, 58),
    (221, 164, 83),
    (200, 133, 59),
    (104, 65, 34),
    BRASS,
}


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Headland material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.72
    if rgb in BELL_COLORS or rgb in (INK, PIN_PAINT):
        surface = tree.nodes.get("Material Output")
        emit = tree.nodes.new("ShaderNodeEmission")
        geometry = tree.nodes.new("ShaderNodeNewGeometry")
        value = tree.nodes.new("ShaderNodeVectorMath")
        value.operation = "DOT_PRODUCT"
        value.inputs[1].default_value = (-0.45, -0.66, 0.41)
        strength = tree.nodes.new("ShaderNodeMath")
        strength.operation = "MULTIPLY_ADD"
        strength.inputs[1].default_value = 0.29
        strength.inputs[2].default_value = 0.72
        emit.inputs["Color"].default_value = (*linear, 1)
        tree.links.new(geometry.outputs["Normal"], value.inputs[0])
        tree.links.new(value.outputs["Value"], strength.inputs[0])
        tree.links.new(strength.outputs["Value"], emit.inputs["Strength"])
        tree.links.new(emit.outputs[0], surface.inputs["Surface"])
        mat.cycles.emission_sampling = "NONE"
        if rgb in BELL_COLORS or rgb == PIN_PAINT:
            return mat
    if rgb in {TEAL, TRAIL}:
        shader.inputs["Roughness"].default_value = 0.70
        shader.inputs["Emission Color"].default_value = (*linear, 1)
        shader.inputs["Emission Strength"].default_value = 0.17
        mat.cycles.emission_sampling = "NONE"

    coords = tree.nodes.new("ShaderNodeTexCoord")
    factors = tree.nodes.new("ShaderNodeVectorMath")
    factors.operation = "MULTIPLY"
    factors.inputs[1].default_value = (1.5, 1.25, 2.8)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.6
    noise.inputs["Detail"].default_value = 5.3
    tone = tree.nodes.new("ShaderNodeValToRGB")
    amplitude = 0.045 if rgb == TRAIL else 0.23
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.004 if rgb == TRAIL else 0.027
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
        name = f"Headland {color}"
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


def font_label(tag: tuple[float, float, float, str], white: Material) -> None:
    x, y, z, value = tag
    curve = bpy.data.curves.new(f"Trail {value}", "FONT")
    curve.body = value
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = 0.385
    curve.extrude = 0.001
    obj = bpy.data.objects.new(f"Painted route plaque {value}", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, z)
    curve.materials.append(white)
    direct_only(obj)


def coast_light(scene: BlenderScene) -> None:
    sun = bpy.data.lights.new("Coastal afternoon", "SUN")
    sun.energy = 2.04
    sun.angle = 0.161
    lamp = bpy.data.objects.new("Southwest daylight", sun)
    bpy.context.collection.objects.link(lamp)
    lamp.rotation_euler = (
        Vector((0.54, 0.52, -0.64)).to_track_quat("-Z", "Y").to_euler()
    )
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.52, 0.65, 0.79, 1)
    ambient.inputs["Strength"].default_value = 0.54
    for position, aimed, power, extent in (
        ((-5.5, -6.2, 5.0), (0, 0, 1), 1090, 7.2),
        ((-7.5, 0.1, 2.45), (0.5, 0, 1.63), 176, 4.7),
        ((-0.3, -3.4, 1.17), (0, 0, 0.28), 88, 3.2),
    ):
        soft = area(position, extent, power)
        soft.rotation_euler = (
            (Vector(aimed) - soft.location).to_track_quat("-Z", "Y").to_euler()
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: Record = {}

    def prepare(capture: Capture) -> BlenderScene:
        index = capture.view.id
        role = index % 10
        if index >= 100:
            state = f"{(index - 100) // 10:02d}"
        else:
            state = "05" if capture.variant == "twin" else "base"
        world = layout["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 0
        scene.view_settings.exposure = 0.0
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.render.image_settings.color_mode = "RGB"
        coast_light(scene)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        if role in (2, 3):
            camera.rotation_euler = (0, 0, 0)
        camera.data.clip_start = 0.02
        scene.camera = camera
        mesh, labels = (
            (collar_eyepiece(world), [])
            if role == 5
            else model(world, request.extra_clutter or preset.background_clutter)
        )
        put_meshes(mesh)
        white = swatch((247, 238, 201))
        for tag in labels:
            font_label(tag, white)
        active.clear()
        active.update(role=role, state=state, cpu_cycles=scene.cycles.device == "CPU")
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        width, height = scene.render.resolution_x, scene.render.resolution_y
        world = layout["worlds"][active["state"]]
        level = world["station"]["walk_level"]
        marks = {key: (*xy, level) for key, xy in world["forecourt_keys"].items()}
        for i, x in enumerate(world["station"]["post_x"]):
            marks[f"post_{i}"] = (x, world["station"]["post_y"], level)
            marks[f"collar_{i}"] = (x, world["station"]["post_y"] - 0.33, level + 0.21)
        if active["role"] == 5:
            marks = {"collar": (0, -0.33, 0.97)}
        else:
            for label, points in world["walks"].items():
                for i, xy in enumerate(points):
                    marks[f"{label}{i}"] = (*xy, level + 0.022)
        pixels = {}
        for key, point in marks.items():
            p = world_to_camera_view(scene, camera, Vector(point))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                pixels[key] = [round(p.x * width, 3), round((1 - p.y) * height, 3)]
        return active | {
            "size_px": [width, height],
            "renderer_locator_seeds_px": pixels,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "captures": [
                {
                    "path": str(data.capture.relative_path),
                    "sha256": data.sha256,
                    "variant": data.capture.variant,
                    "view": data.capture.view.id,
                    **data.findings,
                }
                for data in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
