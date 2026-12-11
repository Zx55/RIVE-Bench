"""Make the photographed yard and record native feature projections."""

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
    CRADLE_Y,
    CURBS,
    Color,
    Vec3,
    bays,
    camera_setup,
    geometry,
    role_for,
    shoe,
)
from .shapes import (
    CONCRETE,
    RUBBER,
    STEEL_DARK,
    TIMBER,
    Surface,
    box,
    cradle,
    curbs,
    dock,
    paving,
)

DARK = (48, 54, 53)
IRON = (110, 115, 115)
STONE = (160, 154, 133)
LEAF = (60, 85, 46)
MUTED_LEAF = (85, 98, 55)
CLAY = (130, 91, 69)
CANVAS = (115, 115, 97)


def is_paving(color: Color) -> bool:
    return len({a - b for a, b in zip(color, CONCRETE, strict=True)}) == 1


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

    if color not in (CONCRETE, STONE, TIMBER, RUBBER, STEEL_DARK) and not is_paving(
        color
    ):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = (
        22 if color == CONCRETE or is_paving(color) else 14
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


def dressed_yard(mats: dict[Color, Material]) -> None:
    rng = random.Random(188)
    for color in (STONE, IRON, LEAF, MUTED_LEAF, CLAY, TIMBER, CANVAS):
        mats[color] = material(color)
    cube(
        "Maintenance shed wall",
        (0, -9.75, 1.57),
        (13.7, 0.28, 3.14),
        mats[STONE],
        0.021,
    )
    cube("Shed plank eave", (0, -9.45, 3.02), (14.15, 0.52, 0.23), mats[TIMBER], 0.024)
    for x in (-4.85, 2.8, 5.05):
        cube("Workshop window", (x, -9.59, 2.02), (1.58, 0.10, 1.24), mats[IRON], 0.017)
        cube(
            "Timber window sill",
            (x, -9.47, 1.40),
            (1.75, 0.16, 0.105),
            mats[TIMBER],
            0.010,
        )
        for offset in (-0.79, 0, 0.79):
            cube(
                "Window upright",
                (x + offset, -9.49, 2.02),
                (0.075, 0.10, 1.25),
                mats[TIMBER],
                0.010,
            )
    cube(
        "Workshop doors", (-2.33, -9.54, 1.28), (1.81, 0.14, 2.58), mats[TIMBER], 0.020
    )
    cube(
        "Door meeting stile",
        (-2.33, -9.43, 1.28),
        (0.045, 0.055, 2.54),
        mats[IRON],
        0.008,
    )
    for x, y in ((-6.2, -4), (3.28, -4.82), (-4.97, -0.29), (6.6, -1.91), (7.32, -3)):
        cube("Weathered planter", (x, y, 0.24), (0.45, 0.39, 0.48), mats[CLAY], 0.036)
        for _ in range(10):
            ico(
                "Planter foliage",
                (
                    x + rng.uniform(-0.19, 0.19),
                    y + rng.uniform(-0.18, 0.18),
                    rng.uniform(0.42, 0.78),
                ),
                (
                    rng.uniform(0.08, 0.18),
                    rng.uniform(0.10, 0.18),
                    rng.uniform(0.08, 0.18),
                ),
                mats[rng.choice((LEAF, MUTED_LEAF))],
            )
    cube(
        "Folded canvas on low bench",
        (4.91, 3.53, 0.48),
        (0.56, 0.32, 0.12),
        mats[CANVAS],
        0.031,
    )
    cube(
        "Scuffed work bench",
        (4.89, 3.53, 0.36),
        (1.2, 0.41, 0.11),
        mats[TIMBER],
        0.021,
    )
    for x in (4.42, 5.36):
        cube("Bench foot", (x, 3.53, 0.16), (0.092, 0.32, 0.32), mats[TIMBER], 0.010)


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> None:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        if role in (2, 3):
            camera = blender.perspective(eye, (aim[0], aim[1] + 0.001, aim[2]), 1)
            camera.rotation_euler = (0, 0, 0)
        else:
            camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        if role in (2, 3):
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = framing
        else:
            camera.data.lens = 12 / math.tan(math.radians(framing / 2))


def clean_hidden_shapes(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    return obj


def dock_features(scene: BlenderScene, camera: Object, mode: str) -> list[Record]:
    result = []
    for bay in bays(mode):
        x, y = bay.center
        x0, x1, y0, y1 = bay.pad
        sx, sy = bay.socket
        result.append(
            {
                "option": bay.letter,
                "cross": rays(scene, camera, (x, y, 0.082)),
                "rest_interior": rays(
                    scene, camera, (x + (x0 + x1) / 2, y + (y0 + y1) / 2, 0.261)
                ),
                "rest_edges": [
                    native(scene, camera, (x + dx, y + dy, 0.261))
                    for dx, dy in ((x0, y0), (x1, y1))
                ],
                "socket": rays(scene, camera, (x + sx, y + sy, 0.096)),
                "socket_rim": native(scene, camera, (x + sx + 0.125, y + sy, 0.247)),
            }
        )
    return result


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The docking footprint differs from the authored source.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.71, 0.79, 0.87, 1)
    sky.inputs["Strength"].default_value = 0.81
    lamp = bpy.data.lights.new("Courtyard daylight", "SUN")
    lamp.energy = 1.54
    lamp.angle = math.radians(14)
    sunlight = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.collection.objects.link(sunlight)
    sunlight.rotation_euler = (0.29, -0.075, 0.07)

    mats: dict[Color, Material] = {}
    objects = []
    paving(objects)
    surfaces("Paved yard", objects, mats, (0, 0, 0), 0.004)
    markings = []
    curbs(markings)
    surfaces("Two banded curb caps", markings, mats, (0, 0, 0), 0.004)
    if request.extra_clutter or preset.background_clutter:
        dressed_yard(mats)

    stages = {}
    for pose in ("tipped", "lowered"):
        for mode in ("primary", "opposite-shoe", "turned-cradle"):
            parts = []
            cradle(parts, mode, pose)
            if pose == "lowered":
                for x in (-1.065, 1.065):
                    for dy in (-0.55, 0.37):
                        cube_point = (x, CRADLE_Y + dy, 0.14)
                        box(parts, cube_point, (0.185, 0.22, 0.28), TIMBER)
            obj = surfaces(
                f"{pose} cradle {mode}", parts, mats, (0, CRADLE_Y, 0), 0.003
            )
            stages[pose, mode] = clean_hidden_shapes(obj)
    layouts = {}
    for mode in ("primary", "changed-sockets"):
        objects = []
        for bay in bays(mode):
            parts = []
            dock(parts, bay)
            objects.append(
                clean_hidden_shapes(
                    surfaces(
                        f"Bay {bay.letter} {mode}", parts, mats, (*bay.center, 0), 0.002
                    )
                )
            )
        layouts[mode] = objects

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        pose = "tipped" if role == 1 else "lowered"
        cradle_mode = "primary" if mode == "changed-sockets" else mode
        for state, obj in stages.items():
            obj.hide_render = obj.hide_viewport = state != (pose, cradle_mode)
        dock_mode = "changed-sockets" if mode == "changed-sockets" else "primary"
        for state, objects in layouts.items():
            for obj in objects:
                obj.hide_render = obj.hide_viewport = state != dock_mode
        camera_for(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, mode = role_for(capture.variant, capture.view.id)
        found: Record = {
            "role": role,
            "state": mode,
            "device": world.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [world.render.resolution_x, world.render.resolution_y],
        }
        if role == 1:
            observed = "opposite-shoe" if mode == "opposite-shoe" else "primary"
            (x0, x1, y0, y1), (px, py) = shoe(observed)
            found |= {
                "cross": rays(world, camera, (0, CRADLE_Y + 0.005, 1.19)),
                "clip": rays(world, camera, (0.927, CRADLE_Y + 0.007, 1.84)),
                "shoe_center": rays(
                    world,
                    camera,
                    ((x0 + x1) / 2, CRADLE_Y + 0.221, 1.19 + (y0 + y1) / 2),
                ),
                "pin": rays(world, camera, (px, CRADLE_Y + 0.289, 1.19 + py)),
                "shoe_corners": [
                    native(world, camera, (x, CRADLE_Y + 0.221, 1.19 + y))
                    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
                ],
                "frame_width_points": [
                    native(world, camera, (x, CRADLE_Y, 1.19 - 0.60))
                    for x in (-1.20, 1.20)
                ],
            }
        if role in (2, 3):
            found["curbs"] = [rays(world, camera, (x, y, 0.274)) for x, y in CURBS]
        if role == 2:
            factor = -1 if mode == "turned-cradle" else 1
            found |= {
                "cross": rays(world, camera, (0, CRADLE_Y, 0.456)),
                "clip": rays(
                    world, camera, (factor * 0.927, CRADLE_Y + factor * 0.65, 0.456)
                ),
                "shoe_depth_ray": rays(
                    world, camera, (factor * 0.55, CRADLE_Y + factor * 0.06, 0.059)
                ),
            }
        if role == 3:
            found["bays"] = dock_features(world, camera, mode)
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
