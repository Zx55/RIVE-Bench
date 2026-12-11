"""Render the quay in CPU Cycles through the case capture pipeline."""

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

from .geometry import at
from .layout import state_for
from .mesh import RGB, Scene, Surface, Vec3
from .model import ALUMINUM, BLOCK, BRONZE, HARDWARE, IVORY, OAK, PAIRS, ROPE, fixture


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Quay material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.66
    if rgb in {ALUMINUM, BRONZE, BLOCK}:
        shader.inputs["Metallic"].default_value = 0.33
        shader.inputs["Roughness"].default_value = 0.42
    if rgb in ROPE.values() or rgb in PAIRS.values():
        shader.inputs["Roughness"].default_value = 0.70
        shader.inputs["Emission Color"].default_value = (*linear, 1)
        shader.inputs["Emission Strength"].default_value = 0.17
        mat.cycles.emission_sampling = "NONE"

    coords = tree.nodes.new("ShaderNodeTexCoord")
    factors = tree.nodes.new("ShaderNodeVectorMath")
    factors.operation = "MULTIPLY"
    factors.inputs[1].default_value = (3.3, 38, 17) if rgb == OAK else (8, 8, 8)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5
    noise.inputs["Detail"].default_value = 2.6
    tone = tree.nodes.new("ShaderNodeValToRGB")
    amplitude = 0.27 if rgb == OAK else (0.17 if min(rgb) > 105 else 0.10)
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.011 if rgb == OAK else 0.005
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


def dressed(scene: Scene) -> None:
    # The rack and plywood cutoffs stay in the dry loading apron.
    x, y = -4.56, 7.64
    for k in range(3):
        scene.box((x, y - 0.04, 0.46 + k * 0.032), (0.94, 0.48, 0.028), OAK)
    scene.box((x + 0.23, y - 0.12, 0.63), (0.37, 0.20, 0.22), HARDWARE)
    scene.box((x + 0.23, y - 0.12, 0.75), (0.38, 0.21, 0.023), ALUMINUM)
    for px in (-5.7, 4.8):
        scene.cylinder((px, 10.38, 0.03), (px, 10.38, 0.55), 0.102, HARDWARE)
        scene.cylinder((px, 10.38, 0.53), (px, 10.38, 0.60), 0.13, ALUMINUM)
    scene.box((5.50, 8.06, 0.29), (0.37, 0.49, 0.58), IVORY)
    scene.box((5.50, 8.06, 0.596), (0.41, 0.53, 0.045), (86, 109, 97))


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
        name = f"Quay {color}"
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
    curve.size = 0.116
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


def witnesses(model: Record, role: int) -> dict[str, Vec3]:
    points = {}
    for i in range(-9, 10):
        for j in range(-4, 16):
            points[f"joint:{i}:{j}"] = (-0.275 + i * 0.65, -0.195 + j * 0.65, 0)
    points["origin"] = (0, 0, 1.193)
    points["red_inlay"] = (1.72, 0.911, 0.014)
    points["teal_inlay"] = (-1.72, 0.965, 0.014)
    if role in (1, 2):
        rope = "red" if role == 1 else "teal"
        guide = model["guides"][rope]
        for name, fraction in (("rope_near", 0.26), ("rope_far", 0.87)):
            points[name] = (*at(guide["angle"], guide["radius"] * fraction), 0.94)
    elif role == 3:
        for rope, (x, y) in model["winch_locations"].items():
            points[f"{rope}_drop"] = (x, y + 0.089, 0.901)
            for k in range(model["blocks"][rope]):
                points[f"{rope}_weight_{k}"] = (x, y + 0.224, 0.67 - 0.144 * k)
    else:
        for letter, pair in model["cleat_pairs"].items():
            for i, (a, r) in enumerate(pair):
                points[f"eye_{letter}{i}"] = (*at(a, r), 0.960)
    return points


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: Record = {}

    def prepare(capture: Capture) -> BlenderScene:
        role, state = state_for(capture.variant, capture.view.id)
        world = layout["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.use_denoising = role != 3
        if role == 3 and request.stage != "prototype":
            scene.cycles.samples = 32
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.22
        scene.render.image_settings.color_mode = "RGB"
        scene.world.use_nodes = True
        block = scene.world.node_tree.nodes["Background"]
        block.inputs["Color"].default_value = (0.54, 0.67, 0.73, 1)
        block.inputs["Strength"].default_value = 0.43
        light((-2.9, -2.1, 8.5), (0, 3, 0), 6.0, 1300)
        light((4.8, 6.9, 7.3), (0, 3, 0), 4.2, 820)
        light((-1.45, 9.4, 3.50), (-1.45, 5.7, 0.70), 4.0, 470)
        volumes, labels = fixture(world, f"{role:02}")
        if request.extra_clutter or preset.background_clutter:
            dressed(volumes)
        put_meshes(volumes)
        white = swatch((244, 242, 223))
        for text, xyz in labels.values():
            font_label(text, xyz, white)

        camera_setting = world["cameras"][f"{role:02}"]
        camera = g.perspective(
            tuple(camera_setting["eye"]),
            tuple(camera_setting["aim"]),
            36 / camera_setting["focal_width"],
        )
        camera.name = capture.view.name
        camera.data.clip_start = 0.03
        if role == 3:
            scene.render.use_border = True
            scene.render.use_crop_to_border = True
            scene.render.border_min_y = 0.115
            scene.render.border_max_y = 0.848
        if role == 4:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = 4.58
            camera.rotation_euler = (0, 0, 0)
        active.clear()
        active.update(
            {
                "role": role,
                "state": state,
                "geometry": world,
                "used_cpu_cycles": scene.cycles.device == "CPU",
            }
        )
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        w, h = scene.render.resolution_x, scene.render.resolution_y
        projected = {}
        for label, xyz in witnesses(active["geometry"], active["role"]).items():
            p = world_to_camera_view(scene, camera, Vector(xyz))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                projected[label] = [round(p.x * w, 4), round((1 - p.y) * h, 4)]
        return active | {
            "camera_type": camera.data.type,
            "size_uncropped_px": [w, h],
            "renderer_audit_witness_projection_px": projected,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "role": c.findings["role"],
                    "state": c.findings["state"],
                    "path": c.capture.relative_path.as_posix(),
                    "sha256": c.sha256,
                    "findings": c.findings,
                }
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
