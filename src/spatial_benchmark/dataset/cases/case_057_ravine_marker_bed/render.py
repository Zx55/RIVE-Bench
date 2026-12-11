"""Generate the checked native Blender captures using CPU Cycles."""

from collections import Counter, defaultdict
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

from .mesh import RGB, Scene, Surface, Vec3
from .model import (
    INK,
    QUARTZ,
    SURVEY_MARKER,
    model,
    triangles_for_blocking,
    visible_witnesses,
)


def swatch(rgb: RGB) -> Material:
    mat = bpy.data.materials.new(f"Ravine material {rgb}")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    linear = tuple(((c / 255) ** 2.05) for c in rgb)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = 0.66
    if rgb == SURVEY_MARKER:
        shader.inputs["Metallic"].default_value = 0.33
        shader.inputs["Roughness"].default_value = 0.42
    if rgb in {QUARTZ, SURVEY_MARKER, INK}:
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
    amplitude = 0.045 if rgb in {SURVEY_MARKER, QUARTZ, INK} else 0.23
    for endpoint, intensity in zip(
        tone.color_ramp.elements, (1 - amplitude, 1 + amplitude), strict=True
    ):
        endpoint.color = (*(c * intensity for c in linear), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = (
        0.004 if rgb in {SURVEY_MARKER, QUARTZ, INK} else 0.027
    )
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
        name = f"Ravine {color}"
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


def font_label(tag: Record, white: Material) -> None:
    value = tag["value"]
    curve = bpy.data.curves.new(f"Station inscription {value}", "FONT")
    curve.body = value
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = tag["height"] * 0.85
    obj = bpy.data.objects.new(f"Signed station {value}", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = tag["at"]
    sense = tag["sign"] * (1 if tag["axis"] == "y" else -1)
    horizontal = Vector((sense, 0, 0) if tag["axis"] == "x" else (0, sense, 0))
    up = Vector((0, 0, 1))
    normal = horizontal.cross(up)

    obj.rotation_euler = Matrix((horizontal, up, normal)).transposed().to_euler()
    curve.materials.append(white)
    direct_only(obj)


def midday(scene: BlenderScene) -> None:
    dawn = bpy.data.lights.new("Sun over ravine", "SUN")
    dawn.energy = 1.74
    dawn.angle = 0.132
    carrier = bpy.data.objects.new("South-east daylight", dawn)
    bpy.context.collection.objects.link(carrier)
    carrier.rotation_euler = (
        Vector((-0.62, 0.33, -0.61)).to_track_quat("-Z", "Y").to_euler()
    )
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.46, 0.60, 0.73, 1)
    ambient.inputs["Strength"].default_value = 0.64
    fill = area((-3.5, -5.2, 8.1), 8.0, 570)
    fill.rotation_euler = (
        (Vector((0, 0, 1)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    )
    for position, aimed, power in (
        ((-8.2, 3.9, 6.5), (0, 3, 2), 890),
        ((3.2, 2.8, 6.9), (4, -4, 1.7), 880),
    ):
        soft = area(position, 8.0, power)
        soft.rotation_euler = (
            (Vector(aimed) - soft.location).to_track_quat("-Z", "Y").to_euler()
        )


def plane_occludes(eye: Vector, corners: list[Vec3], window: tuple) -> bool:
    axis, value, lo, hi, z0, z1 = window
    dim = 1 if axis == "x" else 0
    denom = [point[dim] - eye[dim] for point in corners]
    if any(abs(d) < 1e-7 for d in denom):
        return False
    hit = [(value - eye[dim]) / d for d in denom]
    if min(hit) < 1.0e-5 or max(hit) > 0.9999:
        return False
    for t, p in zip(hit, corners, strict=True):
        u = eye[1 - dim] + t * (p[1 - dim] - eye[1 - dim])
        z = eye[2] + t * (p[2] - eye[2])
        if not (lo + 0.002 < u < hi - 0.002 and z0 + 0.004 < z < z1 - 0.004):
            return False
    return True


def hidden_polygon(
    scene: BlenderScene, camera: Object, points: list[Vec3]
) -> str | None:
    uv = [world_to_camera_view(scene, camera, Vector(v)) for v in points]
    if max(p.z for p in uv) <= camera.data.clip_start:
        return "behind"
    if min(p.z for p in uv) > camera.data.clip_start:
        for side, values in (
            ("left", [-p.x for p in uv]),
            ("right", [p.x - 1 for p in uv]),
            ("bottom", [-p.y for p in uv]),
            ("top", [p.y - 1 for p in uv]),
        ):
            if min(values) > 0.0001:
                return f"frustum:{side}"
    for blocker in triangles_for_blocking():
        if plane_occludes(camera.location, points, blocker):
            return f"rock:{blocker[0]}@{blocker[1]}"
    return None


def hidden_group(
    scene: BlenderScene, camera: Object, group: Scene
) -> dict[str, int] | None:
    results: Counter[str] = Counter()
    for shape in group.surfaces:
        for polygon in shape.polygons:
            hit = hidden_polygon(scene, camera, [shape.vertices[i] for i in polygon])
            if hit is None:
                return None
            results[hit] += 1
    return dict(results)


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: Record = {}

    def prepare(capture: Capture) -> BlenderScene:
        idx = capture.view.id
        role = idx % 10
        state = "base" if idx < 100 else f"{(idx - 100) // 10:02d}"
        w = layout["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 0
        scene.view_settings.exposure = -0.12
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.render.image_settings.color_mode = "RGB"
        midday(scene)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        camera.data.clip_start = 0.02
        scene.camera = camera
        bpy.context.view_layer.update()
        mesh, tags, groups = model(
            w, request.extra_clutter or preset.background_clutter
        )
        excluded = {}
        retained = {}
        for key, (fragment, labels) in groups.items():
            hidden = hidden_group(scene, camera, fragment) if key != role else None
            if hidden is None:
                retained[key] = key == role
                mesh.surfaces.extend(fragment.surfaces)
                tags.extend(labels)
            else:
                excluded[key] = hidden
        put_meshes(mesh)
        white = swatch((248, 240, 222))
        for tag in tags:
            font_label(tag, white)
        active.clear()
        active.update(
            role=role,
            state=state,
            cpu_cycles=scene.cycles.device == "CPU",
            hidden_whole_groups=excluded,
            retained_groups=retained,
        )
        return scene

    def inspect(scene: BlenderScene, camera: Object, _capture: Capture) -> Record:
        width, height = scene.render.resolution_x, scene.render.resolution_y
        w = layout["worlds"][active["state"]]
        pixels = {}
        for name, xyz in visible_witnesses(w, active["role"]).items():
            p = world_to_camera_view(scene, camera, Vector(xyz))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                pixels[name] = [round(p.x * width, 4), round((1 - p.y) * height, 4)]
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
