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
from .model import GOLD, RED, RIM, RUST, WHITE, model, ring_point

BRIGHT_METALS = {GOLD, RED, RIM, RUST, WHITE, (214, 110, 68), (255, 252, 205)}


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Beacon material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.72
    if rgb in BRIGHT_METALS:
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
        if rgb in {WHITE, RED, GOLD}:
            return mat
    if rgb in BRIGHT_METALS:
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
    amplitude = 0.045 if rgb == WHITE else 0.23
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.004 if rgb == WHITE else 0.027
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
        name = f"Beacon {color}"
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


def font_label(
    tag: tuple[float, float, float, float, float, str, RGB],
    materials: dict[RGB, Material],
) -> None:
    x, y, z, w, h, value, ink = tag
    curve = bpy.data.curves.new(f"Engraved {value}", "FONT")
    curve.body = value
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = min(h * 0.97, w / (max(1, len(value)) * 0.61))
    curve.extrude = 0.0004
    obj = bpy.data.objects.new(f"Inlay {value}", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y - 0.004, z)
    obj.rotation_euler = (1.5707963268, 0, 0)
    if ink not in materials:
        materials[ink] = swatch(ink)
    curve.materials.append(materials[ink])
    direct_only(obj)


def workshop_light(scene: BlenderScene) -> None:
    sun = bpy.data.lights.new("Harbor skylight", "SUN")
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
        ((-6.0, -6.5, 6.6), (-4, 0, 1.4), 1250, 8.0),
        ((6.9, -5.6, 5.9), (5, 0, 1.58), 1400, 7.7),
        ((0.0, -3.6, 2.2), (-0.1, 0, 1.62), 148, 3.2),
        ((10.7, -3.3, 2.6), (10, 0, 1.73), 155, 2.4),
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
        state = "base" if index < 100 else f"{(index - 100) // 10:02d}"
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
        workshop_light(scene)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        camera.data.clip_start = 0.02
        scene.camera = camera
        mesh, labels = model(
            world, role, request.extra_clutter or preset.background_clutter
        )
        put_meshes(mesh)
        inks = {}
        for tag in labels:
            font_label(tag, inks)
        active.clear()
        active.update(role=role, state=state, cpu_cycles=scene.cycles.device == "CPU")
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        width, height = scene.render.resolution_x, scene.render.resolution_y
        world = layout["worlds"][active["state"]]
        pose = world["drive"]
        marks = {}
        if active["role"] == 1:
            x, z = -1.153, 1.665
            marks.update(
                {
                    f"crank_axis_{i}": ring_point(x, z, 90 * i, 0.822, -0.219)
                    for i in range(4)
                }
            )
            marks["crank_center"] = (x, -0.214, z)
            for name, a in (
                ("start", pose["start_deg"]),
                ("stop", pose["start_deg"] + pose["sweep_deg"]),
            ):
                marks[f"crank_{name}"] = ring_point(x, z, a, 0.729, -0.287)
        if active["role"] in (2, 3):
            labels = "AB" if active["role"] == 2 else "CD"
            for label in labels:
                d = world["dials"][label]
                x, z = d["x"], 2.01
                marks.update(
                    {
                        f"{label}_axis_{i}": ring_point(x, z, 90 * i, 0.789, -0.166)
                        for i in range(4)
                    }
                )
                marks[f"{label}_red"] = ring_point(x, z, d["red_deg"], 0.721, -0.320)
                marks[f"{label}_ivory"] = ring_point(
                    x, z, d["cream_deg"], 0.615, -0.268
                )
                marks[f"{label}_center"] = (x, -0.357, z)
        if active["role"] == 4:
            x, z = 1.40, 1.87
            marks["red_center"] = (x, -0.263, z)
            marks["red_home"] = ring_point(x, z, 13, 0.581, -0.250)
            marks["red_pulse"] = ring_point(
                x, z, 13 + pose["red_direction"] * pose["test_jog_deg"], 0.41, -0.247
            )
            marks["input_center"] = (0.456, -0.255, 1.855)
            marks["input_home"] = ring_point(0.456, 1.855, 13, 0.297, -0.247)
            marks["input_pulse"] = ring_point(
                0.456, 1.855, 13 + pose["test_jog_deg"], 0.197, -0.256
            )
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
                    **data.findings,
                }
                for data in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
