"""Render the dressed café square in CPU Cycles."""

import math
import random
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene as BlenderScene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as blender
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    STUD,
    Color,
    camera_setup,
    geometry,
    role_for,
    socket,
    tables,
    tangent,
)
from .shapes import (
    BRASS,
    CANVAS,
    CANVAS_DARK,
    CANOPY_SWATCH,
    GRASS,
    LIMESTONE,
    SEAM,
    STEEL,
    STONE,
    TRESTLE,
    Surface,
    Vec3,
    cafe_table,
    planted_socket,
    rail,
    square,
)

VERGE = (115, 133, 72)
TERRACOTTA = (144, 103, 75)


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

    if color not in (
        STONE,
        TRESTLE,
        CANVAS,
        CANVAS_DARK,
        LIMESTONE,
        SEAM,
        GRASS,
        *CANOPY_SWATCH,
    ):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 26 if color in CANOPY_SWATCH else 13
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


def dress(mats: dict[Color, Material]) -> None:
    rng = random.Random(180)
    for color in (VERGE, TERRACOTTA):
        mats[color] = material(color)
    for x, y in ((-6.9, -4.8), (-7.05, 3.85), (6.95, 4.55), (6.95, -2.8)):
        for k in range(24):
            theta = k * 0.91
            spread = rng.uniform(0.25, 0.86)
            z = rng.uniform(3.65, 4.52)
            size = rng.uniform(0.25, 0.56)
            ico(
                "Linden canopy",
                (x + spread * math.sin(theta), y + spread * math.cos(theta), z),
                (size, size, size * 0.72),
                mats[VERGE if k % 4 else GRASS],
            )
    for x, y in ((6.82, 2.25), (-6.85, 1.60), (6.7, -4.5)):
        cylinder("Terracotta tub", (x, y, 0.23), 0.23, 0.46, mats[TERRACOTTA])
        for k in range(8):
            a = k * 2.41
            ico(
                "Patio herb",
                (x + 0.14 * math.cos(a), y + 0.14 * math.sin(a), 0.48),
                (0.13, 0.13, 0.21),
                mats[VERGE],
            )
    for x, y in ((-6.2, 5.35), (5.65, -4.85)):
        cube("Planter curb", (x, y, 0.185), (0.90, 1.39, 0.37), mats[STONE], 0.015)
        for k in range(7):
            t = -0.47 + k * 0.15
            ico(
                "Low curb plants",
                (x + 0.13 * math.sin(k), y + t, 0.44),
                (0.19, 0.21, 0.14),
                mats[GRASS],
            )
    bin_gray = mats.setdefault(STEEL, material(STEEL))
    cylinder("Square litter bin", (-6.15, -3.15, 0.40), 0.23, 0.80, bin_gray)


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> Object:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
    if role == 3:
        camera.rotation_euler = (0, 0, 0)
        camera.data.type = "ORTHO"
        camera.data.sensor_fit = "VERTICAL"
        camera.data.ortho_scale = framing
    else:
        camera.data.type = "PERSP"
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        camera.data.lens = 12 / math.tan(math.radians(framing / 2))
    return camera


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The square photographs use one shared exact layout.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.71, 0.79, 0.88, 1)
    ambient.inputs["Strength"].default_value = 0.75
    light = bpy.data.lights.new("Square daylight", "SUN")
    light.energy = 1.25
    light.angle = math.radians(10)
    sun = bpy.data.objects.new(light.name, light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.19, -0.071, -0.04)

    mats = {}
    surfaces("Paving, covers and trestle", square(), mats, (0, 0, 0), 0.005)
    if preset.background_clutter or request.extra_clutter:
        dress(mats)
    brackets = {}
    for state in ("primary", "turned-bracket"):
        polys = []
        rail(polys, (*STUD, 0.096), tangent(state), True)
        brackets[state] = surfaces(
            f"Mounted bracket {state}", polys, mats, (*STUD, 0), 0.004
        )
    sockets = {}
    for state in ("primary", "socket-offset"):
        polys = []
        planted_socket(polys, state)
        sockets[state] = surfaces(
            f"Round socket {state}", polys, mats, (*socket(state), 0), 0
        )
    for obj in (*brackets.values(), *sockets.values()):
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
    furniture = {}
    for state in ("primary", "no-overview"):
        furniture[state] = []
        for table in tables(state):
            polys = []
            cafe_table(polys, table)
            obj = surfaces(
                f"Café table {table.letter} {state}",
                polys,
                mats,
                (table.west, table.south, 0),
                0.010,
            )
            obj.visible_shadow = False
            obj.visible_diffuse = False
            obj.visible_glossy = False
            furniture[state].append(obj)

    def prepare(capture: Capture) -> BlenderScene:
        role, state = role_for(capture.variant, capture.view.id)
        chosen = (
            ("turned-bracket" if state == "turned-bracket" else "primary", brackets),
            ("socket-offset" if state == "socket-offset" else "primary", sockets),
        )
        for use, objects in chosen:
            for key, obj in objects.items():
                obj.hide_render = obj.hide_viewport = use != key
        for key, objects in furniture.items():
            displayed = key == ("no-overview" if state == "no-overview" else "primary")
            for obj in objects:
                obj.hide_render = obj.hide_viewport = not displayed
        camera_for(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, state = role_for(capture.variant, capture.view.id)
        seam_surface = 0.01
        tx, ty = tangent(state)
        length = math.hypot(tx, ty)
        record: Record = {
            "role": role,
            "state": state,
            "device": world.cycles.device,
            "camera": camera.data.type,
            "native_size": [scene.render.resolution_x, scene.render.resolution_y],
            "stud": rays(scene, camera, (*STUD, 0.18)),
            "socket": rays(scene, camera, (*socket(state), 0.036)),
        }
        if role == 1:
            record["foot_studs"] = [
                native(
                    scene,
                    camera,
                    (STUD[0] + q * tx / length, STUD[1] + q * ty / length, 0.153),
                )
                for q in (-0.55, 0.55)
            ]
            record["registration"] = [
                native(scene, camera, p)
                for p in (
                    (-3, -1, seam_surface),
                    (-3, 1, seam_surface),
                    (-4, 0, seam_surface),
                )
            ]
        if role == 2:
            record["registration"] = [
                native(scene, camera, p)
                for p in (
                    (0, 3, seam_surface),
                    (0, 4, seam_surface),
                    (0, 5, seam_surface),
                )
            ]
        if role == 3:
            record["tables"] = {
                table.letter: [
                    native(scene, camera, (x, y, 0.82))
                    for x in (table.west, table.east)
                    for y in (table.south, table.north)
                ]
                for table in tables(state)
            }
            record["axis_ends"] = [
                native(scene, camera, p)
                for p in (
                    (-6, 0, seam_surface),
                    (6, 0, seam_surface),
                    (0, -4, seam_surface),
                    (0, 5, seam_surface),
                )
            ]
        return record

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {"variant": c.capture.variant, "view": c.capture.view.id, **c.findings}
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
