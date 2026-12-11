"""Native CPU renders and timing-mark survey of two separated rail levels."""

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
    REGISTERS,
    Color,
    Mode,
    Vec3,
    approach,
    camera_setup,
    geometry,
    panels,
    role_for,
    second,
    start,
)
from .shapes import (
    ALUMINUM,
    DARK_WOOD,
    IRON,
    PAVERS,
    RUST,
    WOOD,
    Surface,
    colored_floor,
    maintenance_trolley,
    paving,
    rail_cart,
    registers,
    track,
)

LEAF = (71, 110, 65)
DARK_LEAF = (62, 92, 53)
CLAY = (145, 103, 81)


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
    bsdf.inputs["Roughness"].default_value = 0.6 if color in (IRON, ALUMINUM) else 0.83
    if color in (IRON, ALUMINUM):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color not in (PAVERS, WOOD, DARK_WOOD, RUST) and not is_paving(color):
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


def park_dressing(mats: dict[Color, Material]) -> None:
    rng = random.Random(1104)
    for color in (LEAF, DARK_LEAF, CLAY, IRON, DARK_WOOD, WOOD):
        mats[color] = material(color)
    for x, y, half in (
        (-7.78, -4.70, 0.35),
        (-6.54, 3.83, 0.35),
        (-4.85, 3.61, 0.38),
        (1.73, 2.64, 0.31),
    ):
        cube(
            "Park planter box", (x, y, 0.107), (0.55, 2 * half, 0.22), mats[CLAY], 0.032
        )
        for _ in range(8):
            ico(
                "Native foliage",
                (
                    x + rng.uniform(-0.18, 0.18),
                    y + rng.uniform(-half + 0.05, half - 0.05),
                    rng.uniform(0.21, 0.52),
                ),
                (
                    rng.uniform(0.11, 0.20),
                    rng.uniform(0.11, 0.18),
                    rng.uniform(0.11, 0.19),
                ),
                mats[rng.choice((LEAF, DARK_LEAF))],
            )
    for x in (-7.3, -3.90, -1.70):
        cube(
            "Border kerb", (x, -5.18, 0.10), (2.11, 0.23, 0.23), mats[DARK_WOOD], 0.011
        )
    for x in (-7.14, -5.94):
        cube(
            "Maintenance arc border",
            (x, 4.83, 0.10),
            (1.18, 0.22, 0.23),
            mats[IRON],
            0.016,
        )


def neutral_effects(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    return obj


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> None:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        if role < 4:
            camera = blender.perspective(eye, (aim[0], aim[1] + 0.001, aim[2]), 1)
            camera.rotation_euler = (0, 0, 0)
        else:
            camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        if role < 4:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = framing
        else:
            camera.data.lens = 12 / math.tan(math.radians(framing / 2))


def panel_features(
    scene: BlenderScene, camera: Object, mode: Mode
) -> dict[str, Record]:
    out = {}
    for panel in panels(mode):
        x0, x1, y0, y1 = [coord / 1000 for coord in panel.bounds]
        mid = (x0 + 0.15) if panel.letter == "C" else ((x0 + x1) / 2)
        out[panel.letter] = {
            "color_probe": rays(scene, camera, (mid, (0.35 + y1) / 2, 0.008)),
            "corners": [
                native(scene, camera, (x, y, 0.008)) for x, y in ((x0, y0), (x1, y1))
            ],
            "test_row": native(scene, camera, (mid, 0.55, 0.008))[1],
            "test_column": native(scene, camera, (mid, 0.55, 0.008))[0],
        }
    return out


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The crossing exhibit's layout and calibrated proof differ.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.70, 0.80, 0.89, 1)
    sky.inputs["Strength"].default_value = 0.84
    lamp = bpy.data.lights.new("Park exhibit daylight", "SUN")
    lamp.energy = 1.40
    lamp.angle = math.radians(13)
    sun = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.32, -0.28, 0.08)
    mats: dict[Color, Material] = {}
    for name, make in (
        ("Pavers with one-meter square repeat", paving),
        ("Seated low and raised rail beams", track),
        ("Two unequal paving inlays", registers),
        ("Maintenance trolley off the exhibit rails", maintenance_trolley),
    ):
        parts = []
        make(parts)
        surfaces(name, parts, mats, (0, 0, 0), 0.003 if make != paving else 0.0019)
    if request.extra_clutter or preset.background_clutter:
        park_dressing(mats)

    floor = {}
    for mode in ("primary", "changed-panels"):
        parts = []
        colored_floor(parts, mode)
        floor[mode] = neutral_effects(
            surfaces("Colored paving panels " + mode, parts, mats, (0, 0, 0), 0.001)
        )
    all_carts = {}
    for vertical, xs in ((False, (-7000, -5000, -4000, -3000)), (True, (-4000, -1000))):
        for value in xs:
            parts = []
            rail_cart(parts, value / 1000, vertical)
            x, y = (0, value / 1000) if vertical else (value / 1000, 0)
            name = "Raised blue carrier" if vertical else "Low red carrier"
            all_carts[vertical, value] = neutral_effects(
                surfaces(name, parts, mats, (x, y, 0), 0.001)
            )

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        locations = second(mode) if role == 2 else start(mode)
        for (vertical, value), obj in all_carts.items():
            obj.hide_render = obj.hide_viewport = value != locations[int(vertical)]
        panel_mode = mode if mode == "changed-panels" else "primary"
        for name, obj in floor.items():
            obj.hide_render = obj.hide_viewport = name != panel_mode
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
            data["crossing"] = native(world, camera, (0, 0, 0))
            data["inlays"] = [
                rays(world, camera, (x / 1000, y / 1000, 0.041)) for x, y in REGISTERS
            ]
            data["one_meter"] = [
                native(world, camera, (-2 + i, -1 if role == 3 else -3, 0))
                for i in (0, 1)
            ]
        if role in (1, 2):
            x, y = second(mode) if role == 2 else start(mode)
            data["centers"] = [
                rays(world, camera, (x / 1000, 0, 0.318)),
                rays(world, camera, (0, y / 1000, 1.085)),
            ]
        if role == 3:
            data["panels"] = panel_features(world, camera, mode)
            _, (x, y) = approach(mode)
            data["closest_panel_probe"] = rays(
                world, camera, (float(x) / 1000, float(y) / 1000, 0.009)
            )
            data["rail_height_mm"] = [135, 900]
        return data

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
