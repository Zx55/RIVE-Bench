"""Build the dressed market fixture and inspect the two native contact levels."""

import math
import random
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene as BlenderScene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as blender
from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    RUNNERS,
    TRAY_COLORS,
    Color,
    Vec3,
    camera_setup,
    foot_gap,
    geometry,
    role_for,
    trays,
)
from .shapes import (
    CANVAS,
    CANVAS_DARK,
    DARK,
    GROUND,
    PALE,
    TIMBER,
    WOOD,
    Surface,
    deck_pads,
    fixed_frame,
    legs,
    paving,
    scenery,
    shelter,
    tray,
)

IRON = (68, 73, 76)
STONE = (182, 169, 146)
ORANGE = (203, 135, 54)


def linear(channel: int) -> float:
    return (
        (channel / 255 / 12.92)
        if channel <= 10
        else ((channel / 255 + 0.055) / 1.055) ** 2.4
    )


def material(color: Color) -> Material:
    mat = bpy.data.materials.new(str(color))
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    rgb = tuple(map(linear, color))
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.6 if color in (DARK, IRON) else 0.83
    if color in (DARK, IRON):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color not in (GROUND, STONE, WOOD, TIMBER, CANVAS, CANVAS_DARK, PALE, DARK):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 26 if color in (CANVAS, CANVAS_DARK) else 13
    tex.inputs["Detail"].default_value = 2.6
    range_map = tree.nodes.new("ShaderNodeValToRGB")
    range_map.color_ramp.elements[0].color = (*(channel * 0.83 for channel in rgb), 1)
    range_map.color_ramp.elements[1].color = (*(channel * 1.14 for channel in rgb), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.2
    bump.inputs["Distance"].default_value = 0.011
    tree.links.new(coord.outputs["Object"], tex.inputs["Vector"])
    tree.links.new(tex.outputs["Fac"], range_map.inputs["Fac"])
    tree.links.new(range_map.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def surfaces(
    name: str,
    polygons: list[Surface],
    mats: dict[Color, Material],
    origin: Vec3,
    bevel: float = 0.006,
) -> Object:
    vertices = {}
    faces = []
    colors = []
    for polygon, color in polygons:
        face = []
        for point in polygon:
            vertex = tuple(
                round(value - offset, 7) for value, offset in zip(point, origin)
            )
            face.append(vertices.setdefault(vertex, len(vertices)))
        faces.append(face)
        colors.append(color)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(list(vertices), [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    bpy.context.collection.objects.link(obj)
    slots = dict.fromkeys(colors)
    for index, color in enumerate(slots):
        if color not in mats:
            mats[color] = material(color)
        obj.data.materials.append(mats[color])
        slots[color] = index
    for polygon, color in zip(obj.data.polygons, colors, strict=True):
        polygon.material_index = slots[color]

    if bevel:
        modifier = obj.modifiers.new("Weathered edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        modifier.limit_method = "ANGLE"
        modifier.harden_normals = True
        normal = obj.modifiers.new("Flat timber faces", "WEIGHTED_NORMAL")
        normal.keep_sharp = True

    return obj


def ico(name: str, location: Vec3, scale: Vec3, mat: Material) -> Object:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def native(scene: BlenderScene, camera: Object, point: Vec3) -> list[float]:
    xy = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(xy.x * scene.render.resolution_x, 3),
        round((1 - xy.y) * scene.render.resolution_y, 3),
    ]


def rays(scene: BlenderScene, camera: Object, point: Vec3) -> Record:
    feature = Vector(point)
    chart = world_to_camera_view(scene, camera, feature)
    if camera.data.type == "ORTHO":
        direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        span = (feature - camera.location).dot(direction)
        origin = feature - span * direction
    else:
        origin = camera.location
        vector = feature - origin
        span, direction = vector.length, vector.normalized()
    ok, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), origin, direction, distance=span + 0.03
    )
    return {
        "pixel": native(scene, camera, point),
        "in_frame": bool(0 < chart.x < 1 and 0 < chart.y < 1 and chart.z > 0),
        "object": obj.name if ok else None,
    }


def market_dressing(mats: dict[Color, Material]) -> None:
    rng = random.Random(307)
    for color in (IRON, ORANGE, STONE, TIMBER):
        mats[color] = material(color)
    cube(
        "Across-court market frontage",
        (0, -9.3, 1.62),
        (14.8, 0.21, 3.24),
        mats[STONE],
        0.022,
    )
    for x in (-5.65, -3.66, -1.54, 0.59, 2.73, 4.9):
        cube(
            "Dark shop window", (x, -9.16, 2.02), (1.33, 0.058, 1.38), mats[IRON], 0.015
        )
        cube(
            "Weathered window lintel",
            (x, -9.12, 2.73),
            (1.47, 0.102, 0.115),
            mats[TIMBER],
            0.012,
        )
        cube(
            "Window divider",
            (x, -9.107, 2.02),
            (0.068, 0.054, 1.31),
            mats[TIMBER],
            0.006,
        )
    cube(
        "Folded paper liner",
        (0.85, -0.02, 1.401),
        (0.42, 0.38, 0.018),
        mats[CANVAS],
        0.016,
    )
    cube(
        "Folded market cloth",
        (2.65, 0.33, 1.403),
        (0.48, 0.40, 0.034),
        mats[TIMBER],
        0.012,
    )
    for n in range(8):
        x = -2.43 + rng.uniform(-0.42, 0.42)
        y = -0.13 + rng.uniform(-0.28, 0.22)
        radius = rng.uniform(0.064, 0.087)
        ico(
            "Loose citrus",
            (x, y, 1.38 + radius),
            (radius, radius * 0.92, radius * 1.08),
            mats[ORANGE],
        )


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> None:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
    camera.data.sensor_fit = "VERTICAL"
    camera.data.sensor_height = 24
    if role == 2:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = framing
    else:
        camera.data.type = "PERSP"
        camera.data.lens = 12 / math.tan(math.radians(framing / 2))


def disable_unseen_effects(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    return obj


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The fixed tray and ledger layout differs from the query world."
        )
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.69, 0.78, 0.88, 1)
    sky.inputs["Strength"].default_value = 0.80
    lamp = bpy.data.lights.new("Market daylight", "SUN")
    lamp.energy = 1.48
    lamp.angle = math.radians(15)
    sunlight = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.collection.objects.link(sunlight)
    sunlight.rotation_euler = (0.32, -0.061, 0.08)

    mats: dict[Color, Material] = {CANVAS: material(CANVAS), TIMBER: material(TIMBER)}
    fixed: list[Surface] = []
    paving(fixed)
    shelter(fixed)
    fixed_frame(fixed)
    if request.extra_clutter or preset.background_clutter:
        scenery(fixed)
    surfaces(
        "Fixed market frame, canopy and red trestle", fixed, mats, (0, 0, 0), 0.004
    )
    if request.extra_clutter or preset.background_clutter:
        market_dressing(mats)

    table_states = {}
    for mode in ("primary", "swapped-trays"):
        setup = []
        for x, tag in zip(RUNNERS, trays(mode), strict=True):
            m = []
            tray(m, x, TRAY_COLORS[tag])
            obj = surfaces(f"Tray {tag} {mode}", m, mats, (x, 0, 0), 0.004)
            setup.append(disable_unseen_effects(obj))
        table_states[mode] = setup
    pad_states = {}
    for mode in ("primary", "closed-gap"):
        m = []
        deck_pads(m, mode)
        pad_states[mode] = disable_unseen_effects(
            surfaces(f"Rear pads {mode}", m, mats, (0, 0, 0), 0.003)
        )
    upright_states = {}
    for mode in ("primary", "grounded-leg"):
        m = []
        legs(m, mode)
        upright_states[mode] = disable_unseen_effects(
            surfaces(f"Ledger feet {mode}", m, mats, (0, 0, 0), 0.004)
        )

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        variant_trays = "swapped-trays" if mode == "swapped-trays" else "primary"
        variant_pads = "closed-gap" if mode == "closed-gap" else "primary"
        variant_feet = "grounded-leg" if mode == "grounded-leg" else "primary"
        for key, objects in table_states.items():
            for obj in objects:
                obj.hide_render = obj.hide_viewport = key != variant_trays
        for subset, value in (
            (pad_states, variant_pads),
            (upright_states, variant_feet),
        ):
            for key, obj in subset.items():
                obj.hide_render = obj.hide_viewport = key != value
        camera_for(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, mode = role_for(capture.variant, capture.view.id)
        found: Record = {
            "role": role,
            "state": mode,
            "device": world.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [scene.render.resolution_x, scene.render.resolution_y],
        }
        if role == 1:
            found["trays"] = [rays(scene, camera, (x, -0.64, 1.373)) for x in RUNNERS]
            found["cap_pixels"] = [
                native(scene, camera, (x, -1.281, 1.217)) for x in RUNNERS
            ]
        if role == 2:
            found["gap_rays"] = [
                rays(scene, camera, (x, -0.59, 1.075)) for x in RUNNERS
            ]
            found["cap_pixels"] = [
                native(scene, camera, (x, 1.237, 1.217)) for x in RUNNERS
            ]
        if role == 3:
            found["feet"] = [
                {
                    "lower": native(scene, camera, (x, 0.825, foot_gap(mode, slot))),
                    "paving": native(scene, camera, (x, 0.825, 0)),
                    "sample": rays(scene, camera, (x, 0.81, 0.066)),
                }
                for slot, x in enumerate((-1.58, 1.58))
            ]
        return found

    def finish(_where: Path, records: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    **item.findings,
                }
                for item in records
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
