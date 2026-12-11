"""Build native orthographic projections and record their signed metrology."""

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
    ANCHORS,
    SPOTS,
    Color,
    Mode,
    Vec3,
    camera_setup,
    geometry,
    role_for,
    spokes,
    tip,
)
from .shapes import (
    ALUMINUM,
    BRASS,
    CAP,
    PAVERS,
    ROOF,
    STEEL,
    TILE,
    WOOD,
    Surface,
    anchors,
    courtyard,
    hanging_tabs,
    jigs,
    loose_work,
    sculpture_cover,
)

LEAF = (65, 105, 63)
MUTED_LEAF = (91, 113, 62)
POT = (137, 107, 84)


def is_paving(color: Color) -> bool:
    return len({a - b for a, b in zip(color, PAVERS, strict=True)}) == 1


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
    bsdf.inputs["Roughness"].default_value = (
        0.6 if color in (STEEL, BRASS, ALUMINUM) else 0.83
    )
    if color in (STEEL, BRASS, ALUMINUM):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color not in (PAVERS, WOOD, ROOF, CAP, TILE) and not is_paving(color):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = (
        22 if color == PAVERS or is_paving(color) else 14
    )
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


def inspected_finish(color: Color) -> Material:
    """Use shaded inspection fill independent of position beneath the sleeve."""
    mat = bpy.data.materials.new(f"Inspection painted finish {color}")
    mat.use_nodes = True
    tree = mat.node_tree
    output = tree.nodes.get("Material Output")
    paint = tree.nodes.new("ShaderNodeEmission")
    paint.inputs["Color"].default_value = (*map(linear, color), 1)
    normal = tree.nodes.new("ShaderNodeNewGeometry")
    dot = tree.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-0.31, -0.42, 0.85)
    strength = tree.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY_ADD"
    strength.inputs[1].default_value = 0.18
    strength.inputs[2].default_value = 0.87
    tree.links.new(normal.outputs["Normal"], dot.inputs[0])
    tree.links.new(dot.outputs["Value"], strength.inputs[0])
    tree.links.new(strength.outputs[0], paint.inputs["Strength"])
    tree.links.new(paint.outputs["Emission"], output.inputs["Surface"])
    return mat


def workshop_dressing(mats: dict[Color, Material]) -> None:
    rng = random.Random(998)
    for color in (LEAF, MUTED_LEAF, POT, STEEL, WOOD, TILE):
        mats[color] = material(color)
    for x, y, half in (
        (-4.69, -2.61, 0.40),
        (3.67, -0.22, 0.37),
        (5.44, 2.56, 0.43),
        (5.98, 4.31, 0.34),
        (-5.47, 2.71, 0.32),
        (6.06, -3.81, 0.43),
    ):
        cube(
            "Workshop dark clay planter",
            (x, y, 0.186),
            (0.71, 2 * half, 0.38),
            mats[POT],
            0.043,
        )
        for _ in range(9):
            ico(
                "Coarse courtyard foliage",
                (
                    x + rng.uniform(-0.25, 0.25),
                    y + rng.uniform(-half + 0.03, half - 0.03),
                    rng.uniform(0.37, 0.69),
                ),
                (
                    rng.uniform(0.11, 0.22),
                    rng.uniform(0.13, 0.21),
                    rng.uniform(0.13, 0.23),
                ),
                mats[rng.choice((LEAF, MUTED_LEAF))],
            )
    for x, y in ((-3.94, -3.62), (4.96, 0.89)):
        cube(
            "Stone workshop post foot",
            (x, y, 0.115),
            (0.41, 0.38, 0.23),
            mats[TILE],
            0.013,
        )
        cube(
            "Stone workshop column", (x, y, 1.52), (0.30, 0.30, 3.04), mats[TILE], 0.016
        )
        cube(
            "Stone workshop capital",
            (x, y, 3.08),
            (0.48, 0.40, 0.15),
            mats[TILE],
            0.012,
        )
    cube("Left hose roll", (-4.19, 0.64, 0.21), (0.27, 0.62, 0.42), mats[STEEL], 0.085)
    cube(
        "Folded canvas on maintenance side",
        (5.02, -3.54, 0.91),
        (0.34, 0.19, 0.065),
        mats[WOOD],
        0.031,
    )


def hide_effects(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    return obj


def set_camera(scene: BlenderScene, capture: Capture, role: int) -> None:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        target = (aim[0], aim[1] + 0.001, aim[2]) if role == 3 else aim
        camera = blender.perspective(eye, target, 1)
        camera.name = capture.view.name
        if role == 3:
            camera.rotation_euler = (0, 0, 0)
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        if role < 4:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = framing
        else:
            camera.data.lens = 12 / math.tan(math.radians(framing / 2))


def anchor_features(scene: BlenderScene, camera: Object, role: int) -> list[Record]:
    inputs = {
        1: [
            (i, x, y - 0.251, 0.435) for i, (x, y) in enumerate(ANCHORS) if i in (0, 1)
        ],
        2: [
            (i, x - 0.251, y, 0.435) for i, (x, y) in enumerate(ANCHORS) if i in (0, 2)
        ],
        3: [(i, x, y, 0.526) for i, (x, y) in enumerate(ANCHORS)],
    }[role]
    return [{"index": idx, **rays(scene, camera, (x, y, z))} for idx, x, y, z in inputs]


def spare_features(
    scene: BlenderScene, camera: Object, mode: Mode
) -> dict[str, Record]:
    values = {}
    for spoke in spokes(mode):
        x, y = SPOTS[spoke.place]
        dx, dy = spoke.direction
        distance = math.hypot(dx, dy)
        sx, sy = x + dx, y + dy
        along = 0.078 / distance
        values[spoke.letter] = {
            "jig": spoke.place,
            "base": rays(scene, camera, (x, y, 0.220)),
            "tip": native(scene, camera, (sx, sy, 0.169)),
            "tip_inside": rays(
                scene, camera, (sx - along * dx, sy - along * dy, 0.171)
            ),
            "shaft": rays(scene, camera, (x + dx * 0.51, y + dy * 0.51, 0.171)),
        }
    return values


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The authoring job carries a different sculpture frame.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.71, 0.82, 0.92, 1)
    ambient.inputs["Strength"].default_value = 0.84
    light = bpy.data.lights.new("Sculpture yard daylight", "SUN")
    light.energy = 1.4
    light.angle = math.radians(14)
    sun = bpy.data.objects.new(light.name, light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.35, -0.13, 0.12)
    mats: dict[Color, Material] = {}
    for label, make in (
        ("Wide pavers and opaque far service wall", courtyard),
        ("Four orientation blocks", anchors),
        ("Opaque sleeve and steel uprights", sculpture_cover),
        ("Unattached spare bracket on bench", loose_work),
    ):
        mesh = []
        make(mesh)
        surfaces(label, mesh, mats, (0, 0, 0), 0.003 if make != courtyard else 0.002)
    if preset.background_clutter or request.extra_clutter:
        workshop_dressing(mats)

    pendants = {}
    coats = {}
    for mode in ("primary", "x-reversed", "y-reversed"):
        mesh = []
        hanging_tabs(mesh, mode)
        for _, color in mesh:
            if color not in coats:
                coats[color] = inspected_finish(color)
        pendants[mode] = hide_effects(
            surfaces("Hanging base and tip " + mode, mesh, coats, (0, 0, 0), 0.002)
        )
    holders = {}
    for mode in ("primary", "spokes-swapped"):
        mesh = []
        jigs(mesh, mode)
        holders[mode] = hide_effects(
            surfaces("Plan spare spoke jigs " + mode, mesh, mats, (0, 0, 0), 0.002)
        )

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        for key, part in pendants.items():
            selected = mode if mode in ("x-reversed", "y-reversed") else "primary"
            part.hide_render = part.hide_viewport = key != selected
        for key, blanks in holders.items():
            selected = mode if mode == "spokes-swapped" else "primary"
            blanks.hide_render = blanks.hide_viewport = key != selected
        set_camera(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, mode = role_for(capture.variant, capture.view.id)
        measurement: Record = {
            "role": role,
            "state": mode,
            "device": world.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [world.render.resolution_x, world.render.resolution_y],
        }
        if role < 4:
            measurement["anchors"] = anchor_features(world, camera, role)
        x, y = tip(mode)
        if role in (1, 2):
            measurement["base_tab"] = rays(world, camera, (0, 0, 1.263))
            measurement["tip_tab"] = rays(world, camera, (x, y, 1.403))
        if role == 3:
            measurement["hidden_tabs"] = [
                rays(world, camera, (0, 0, 1.263)),
                rays(world, camera, (x, y, 1.403)),
            ]
            measurement["spokes"] = spare_features(world, camera, mode)
        return measurement

    def finish(_where: Path, records: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {"variant": r.capture.variant, "view": r.capture.view.id, **r.findings}
                for r in records
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
