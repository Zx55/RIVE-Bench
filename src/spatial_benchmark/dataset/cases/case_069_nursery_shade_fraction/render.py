"""Generate the checked native Blender captures using CPU Cycles."""

from collections import defaultdict
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene as BlenderScene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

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
from .model import (
    CHART_BLUE,
    CHART_YELLOW,
    CREAM,
    ORANGE,
    VIVID_GREEN,
    VIVID_RUST,
    shade_locators,
    world,
)

BRIGHT_METALS = {CREAM, CHART_BLUE, CHART_YELLOW, ORANGE, VIVID_GREEN, VIVID_RUST}


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Nursery material {rgb}")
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
        if rgb in BRIGHT_METALS:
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
    amplitude = 0.045 if rgb == CREAM else 0.23
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.004 if rgb == CREAM else 0.027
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
        name = f"Nursery {color}"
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


def font_label(tag: tuple, material: Material) -> None:
    pos, xx, yy, w, h, value = tag
    curve = bpy.data.curves.new(f"Survey label {value}", "FONT")
    curve.body = value
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = min(h * 0.99, w / (max(1, len(value)) * 0.64))
    curve.extrude = 0.00035
    obj = bpy.data.objects.new(value, curve)
    bpy.context.collection.objects.link(obj)
    x, y = Vector(xx), Vector(yy)
    normal = x.cross(y)
    obj.location = Vector(pos) + normal * 0.003
    obj.rotation_euler = Matrix((x, y, normal)).transposed().to_euler()
    curve.materials.append(material)
    direct_only(obj)


def daylight(scene: BlenderScene, role: int, configuration: Record) -> None:
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.58, 0.70, 0.79, 1)
    sky.inputs["Strength"].default_value = 0.26 if role == 1 else 0.69
    if role == 1:
        sx, sy = configuration["sun_run_per_height"]
        sun = bpy.data.lights.new("Parallel test sunlight", "SUN")
        sun.energy = 2.95
        sun.angle = 0.007
        obj = bpy.data.objects.new("Sun vector from calibration fixture", sun)
        obj.rotation_euler = Vector((sx, sy, -1.0)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(obj)
    else:
        pos = Vector((0.3, -4.2, 7.9))
        fill = area(pos, 12.0, 1150.0)
        fill.rotation_euler = (
            (Vector((-1.6, 1.2, 0.65)) - fill.location)
            .to_track_quat("-Z", "Y")
            .to_euler()
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: Record = {}

    def prepare(capture: Capture) -> BlenderScene:
        index = capture.view.id
        role = index % 10
        state = "base" if index < 100 else f"{(index - 100) // 10:02d}"
        configuration = layout["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 0
        scene.view_settings.exposure = -0.25
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.render.image_settings.color_mode = "RGB"
        daylight(scene, role, configuration)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        camera.data.clip_start = 0.02
        scene.camera = camera
        mesh, labels = world(configuration, f"{role:02d}")
        put_meshes(mesh)
        ink = swatch(CREAM)
        for tag in labels:
            font_label(tag, ink)
        active.clear()
        active.update(role=role, state=state, cpu_cycles=scene.cycles.device == "CPU")
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        width, height = scene.render.resolution_x, scene.render.resolution_y
        configuration = layout["worlds"][active["state"]]
        marks = shade_locators(configuration, active["role"])
        pixels = {}
        for key, point in marks.items():
            p = world_to_camera_view(scene, camera, Vector(point))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                pixels[key] = [round(p.x * width, 3), round((1 - p.y) * height, 3)]
        return active | {
            "size_px": [width, height],
            "renderer_locator_seeds_px": pixels,
            "capture_stage": [
                "test sun",
                "upper survey",
                "lower check",
                "fitted stop",
                "pre-fitting",
            ][active["role"] - 1],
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
