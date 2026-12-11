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
from .model import (
    DRUM,
    GOLD,
    INK,
    MARKER,
    PALE,
    STEEL,
    STONE,
    TEMPLATE,
    WOOD,
    fixture,
    visible_marks,
)


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Cradle material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.66
    if rgb in {STEEL, DRUM, GOLD}:
        shader.inputs["Metallic"].default_value = 0.33
        shader.inputs["Roughness"].default_value = 0.42
    if rgb in {PALE, MARKER, INK}:
        shader.inputs["Roughness"].default_value = 0.70
        shader.inputs["Emission Color"].default_value = (*linear, 1)
        shader.inputs["Emission Strength"].default_value = 0.17
        mat.cycles.emission_sampling = "NONE"

    coords = tree.nodes.new("ShaderNodeTexCoord")
    factors = tree.nodes.new("ShaderNodeVectorMath")
    factors.operation = "MULTIPLY"
    factors.inputs[1].default_value = (3.3, 38, 17) if rgb == WOOD else (8, 8, 8)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5
    noise.inputs["Detail"].default_value = 2.6
    tone = tree.nodes.new("ShaderNodeValToRGB")
    amplitude = (
        0.25
        if rgb in {WOOD, STONE, TEMPLATE}
        else 0.05
        if rgb in {MARKER, PALE, INK}
        else 0.13
    )
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.011 if rgb == WOOD else 0.005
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
        name = f"Cradle {color}"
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
    curve.size = 0.242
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


def outside_view(scene: BlenderScene, camera: Object, solids: Scene) -> str | None:
    """Cull movable meshes only when every vertex is beyond one image half-space."""
    coordinates = [
        world_to_camera_view(scene, camera, Vector(xyz))
        for shape in solids.surfaces
        for xyz in shape.vertices
    ]
    if min(p.z for p in coordinates) <= 0.02:
        return None
    for side, values in (
        ("left", [-p.x for p in coordinates]),
        ("right", [p.x - 1 for p in coordinates]),
        ("below", [-p.y for p in coordinates]),
        ("above", [p.y - 1 for p in coordinates]),
    ):
        if min(values) > 0.001:
            return side
    return None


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
        scene.view_settings.exposure = -0.09
        scene.render.image_settings.color_mode = "RGB"
        scene.world.use_nodes = True
        bg = scene.world.node_tree.nodes["Background"]
        bg.inputs["Color"].default_value = (0.58, 0.68, 0.76, 1)
        bg.inputs["Strength"].default_value = 0.44
        light((-1, -3.5, 7.5), (3, 0, 0), 5.4, 1390)
        light((8.7, 3.3, 8.3), (6, 1, 0), 4.4, 1780)
        light((4.2, -5.2, 6.5), (5, -4, 0), 5.1, 1050)
        cam = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        cam.data.clip_start = 0.02
        cam.name = capture.view.name
        scene.camera = cam
        bpy.context.view_layer.update()
        meshes, labels, pads = fixture(
            world, request.extra_clutter or preset.background_clutter
        )
        excluded = {}
        for name, group in pads.items():
            edge = outside_view(scene, cam, group)
            if edge is None:
                meshes.surfaces.extend(group.surfaces)
            else:
                excluded[name] = edge
        visible = set(pads) - excluded.keys()
        expected = ({"west"}, {"south"}, {"A", "B"}, {"C", "D"})[role - 1]
        if visible != expected:
            raise ValueError(
                f"Roller groups leaking into source view {role}: {visible}"
            )
        put_meshes(meshes)
        paint = swatch(PALE)
        for letter, xyz in labels.items():
            font_label(letter, xyz, paint)
        active.clear()
        active.update(
            role=role,
            state=key,
            excluded_by_image_halfspace=excluded,
            cpu_cycles=scene.cycles.device == "CPU",
        )
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        w, h = scene.render.resolution_x, scene.render.resolution_y
        projected = {}
        world = layout["worlds"][active["state"]]
        for name, xyz in visible_marks(world, active["role"]).items():
            p = world_to_camera_view(scene, camera, Vector(xyz))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                projected[name] = [round(p.x * w, 4), round((1 - p.y) * h, 4)]
        return active | {"size_px": [w, h], "renderer_locator_seeds_px": projected}

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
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
