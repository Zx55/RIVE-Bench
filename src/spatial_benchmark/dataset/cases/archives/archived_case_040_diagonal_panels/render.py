"""Native orthographic elevation pair and the independently marked approach."""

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
    PANELS,
    RADIUS,
    Color,
    Mode,
    Vec3,
    camera_setup,
    ends,
    geometry,
    panels,
    role_for,
    view_sign,
)
from .shapes import (
    BRASS,
    CREAM,
    PAVERS,
    ROOF,
    STEEL,
    STONE,
    Surface,
    anchors,
    canopy,
    plaza,
    sculpture,
    view_marker,
)

LEAF = (69, 106, 63)
POT = (141, 101, 77)
WOOD = (124, 95, 74)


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
    bsdf.inputs["Roughness"].default_value = 0.6 if color in (STEEL, BRASS) else 0.83
    if color in (STEEL, BRASS):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color not in (PAVERS, WOOD, ROOF, STONE) and not is_paving(color):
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


def lacquer(color: Color) -> Material:
    mat = bpy.data.materials.new(f"Uniform painted face {color}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.new("ShaderNodeEmission")
    shader.inputs["Color"].default_value = (*map(linear, color), 1)
    shader.inputs["Strength"].default_value = 0.79
    mat.node_tree.links.new(
        shader.outputs["Emission"], nodes.get("Material Output").inputs["Surface"]
    )
    return mat


def exterior_dressing(mats: dict[Color, Material]) -> None:
    rng = random.Random(119)
    for color in (LEAF, POT, WOOD, STEEL, STONE):
        mats[color] = material(color)
    for x, y in (
        (-10.4, -5.0),
        (10.4, -5.1),
        (-10.7, 5.1),
        (10.7, 5.4),
        (-5.9, 9.6),
        (5.6, 9.66),
    ):
        cube("Low plaza planter", (x, y, 0.21), (0.88, 0.75, 0.42), mats[POT], 0.047)
        for _ in range(10):
            ico(
                "Broad evergreen foliage",
                (
                    x + rng.uniform(-0.33, 0.33),
                    y + rng.uniform(-0.27, 0.27),
                    rng.uniform(0.40, 0.67),
                ),
                (
                    rng.uniform(0.13, 0.22),
                    rng.uniform(0.13, 0.23),
                    rng.uniform(0.13, 0.24),
                ),
                mats[LEAF],
            )
    for x, y in ((-9.43, -2.96), (9.40, -2.54), (1.9, 9.12), (-1.8, 9.12)):
        cube("Simple plaza bench", (x, y, 0.47), (1.52, 0.49, 0.084), mats[WOOD], 0.016)
        for dx in (-0.53, 0.53):
            cube(
                "Bench trestle",
                (x + dx, y, 0.23),
                (0.095, 0.42, 0.44),
                mats[STEEL],
                0.009,
            )


def no_spill(obj: Object) -> Object:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    return obj


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> None:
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


def check_anchors(scene: BlenderScene, camera: Object, role: int) -> list[Record]:
    in_view = {
        1: [
            (i, x, y - 0.267, 0.485) for i, (x, y) in enumerate(ANCHORS) if i in (0, 1)
        ],
        2: [
            (i, x - 0.272, y, 0.485) for i, (x, y) in enumerate(ANCHORS) if i in (0, 2)
        ],
        3: [(i, x, y, 0.599) for i, (x, y) in enumerate(ANCHORS)],
    }[role]
    return [{"index": n, **rays(scene, camera, (x, y, z))} for n, x, y, z in in_view]


def features(scene: BlenderScene, camera: Object, mode: Mode) -> dict[str, Record]:
    found = {}
    for panel in panels(mode):
        first, last = ends(panel)
        found[panel.letter] = {
            "brass": rays(scene, camera, (*first, 2.555)),
            "pale": rays(scene, camera, (*last, 2.506)),
            "face": rays(scene, camera, (*panel.center, 1.755)),
            "diameter_columns": [
                native(scene, camera, (first[0] + dx, first[1] + dy, 2.556))[0]
                for dx, dy in (
                    ((-RADIUS, 0), (RADIUS, 0))
                    if camera.location.y < -13
                    else ((0, RADIUS), (0, -RADIUS))
                )
            ],
        }
    return found


def approach_coverage(scene: BlenderScene, mode: Mode) -> dict[str, list[str]]:
    sign = view_sign(mode)
    direction = Vector((sign, 1, 0)).normalized()
    across = Vector((1, -sign, 0)).normalized()
    graph = bpy.context.evaluated_depsgraph_get()
    coverage = {}
    for body in panels(mode):
        endpoints = sorted(across.dot(Vector((*end, 0))) for end in ends(body))
        lo, hi = endpoints[0] - RADIUS + 0.007, endpoints[1] + RADIUS - 0.007
        hits = []
        for tick in range(19):
            coordinate = lo + (hi - lo) * tick / 18
            near = direction * 35 + across * coordinate + Vector((0, 0, 1.755))
            ok, _, _, _, obj, _ = scene.ray_cast(graph, near, -direction, distance=65)
            hits.append(obj.name if ok else "")
        coverage[body.letter] = hits
    return coverage


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The calibrated sculptures and poses disagree with this job.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.69, 0.79, 0.91, 1)
    sky.inputs["Strength"].default_value = 0.86
    lamp = bpy.data.lights.new("Plaza afternoon daylight", "SUN")
    lamp.energy = 1.42
    lamp.angle = math.radians(16)
    sun = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.37, -0.17, 0.14)
    mats: dict[Color, Material] = {}
    for name, make in (
        ("Dressed square paving grid", plaza),
        ("Opaque canopy with banded southwest post", canopy),
        ("Four separate paving datum blocks", anchors),
    ):
        bits = []
        make(bits)
        surfaces(name, bits, mats, (0, 0, 0), 0.0025)
    if preset.background_clutter or request.extra_clutter:
        exterior_dressing(mats)

    plain = mats.copy()
    for paint in (BRASS, CREAM, STEEL, *(p.color for p in PANELS)):
        plain[paint] = lacquer(paint)
    displays = {}
    for mode in ("primary", "other-x", "other-y"):
        pieces = []
        for panel in panels(mode):
            bits = []
            sculpture(bits, panel)
            pieces.append(
                no_spill(
                    surfaces(
                        f"Colored panel {panel.letter} {mode}",
                        bits,
                        plain,
                        (*panel.center, 0),
                        0.001,
                    )
                )
            )
        displays[mode] = pieces
    arrows = {}
    for mode in ("primary", "other-approach"):
        bits = []
        view_marker(bits, mode)
        arrows[mode] = no_spill(
            surfaces(f"On-site viewing stripe {mode}", bits, mats, (0, 0, 0), 0)
        )

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        for value, parts in displays.items():
            selected = mode if mode in ("other-x", "other-y") else "primary"
            for part in parts:
                part.hide_viewport = part.hide_render = value != selected
        for value, part in arrows.items():
            selected = mode if mode == "other-approach" else "primary"
            part.hide_viewport = part.hide_render = value != selected
        camera_for(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, mode = role_for(capture.variant, capture.view.id)
        data: Record = {
            "role": role,
            "state": mode,
            "device": world.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [world.render.resolution_x, world.render.resolution_y],
        }
        if role < 4:
            data["anchors"] = check_anchors(world, camera, role)
        if role in (1, 2):
            data["scale_bands"] = [
                rays(
                    world,
                    camera,
                    (-7.65, -6.789, z) if role == 1 else (-7.749, -6.69, z),
                )
                for z in (1.04, 3.04)
            ]
            data["panels"] = features(world, camera, mode)
        if role == 3:
            sign = view_sign(mode)
            data["marker"] = {
                "ring": rays(world, camera, (sign * 10.1, 10.1, 0.015)),
                "stripe": rays(world, camera, (sign * 8.9, 8.9, 0.015)),
                "diag_end": native(world, camera, (sign * 8.06, 8.06, 0.015)),
            }
            data["hidden_panels"] = [
                rays(world, camera, (*p.center, 2.20)) for p in panels(mode)
            ]
            data["approach_coverage"] = approach_coverage(world, mode)
        return data

    def finish(_path: Path, rows: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {"variant": r.capture.variant, "view": r.capture.view.id, **r.findings}
                for r in rows
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
