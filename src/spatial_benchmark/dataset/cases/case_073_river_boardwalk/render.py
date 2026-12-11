"""Render the dressed boardwalk in CPU Cycles and capture native evidence checks."""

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
    COVER_END_Y,
    SHORE_START,
    STATIONS,
    WALL_TOP,
    Color,
    Scene,
    Vec3,
    boats_for,
    camera_setup,
    geometry,
    interpolate,
    role_for,
    target,
)
from .shapes import (
    DARK,
    EARTH,
    IRON,
    PLANT,
    ROOF,
    SLAT,
    STONE,
    WATER,
    WOOD,
    Surface,
    canoe,
    ramp,
    structure,
    terrain,
)

WEATHERED = (109, 97, 74)
REED = (114, 120, 69)
LIGHT_REED = (151, 143, 80)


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
    bsdf.inputs["Roughness"].default_value = 0.39 if color == WATER else 0.79
    if color in (IRON, ROOF):
        bsdf.inputs["Metallic"].default_value = 0.30
    if color not in (WATER, WOOD, DARK, SLAT, STONE, EARTH, ROOF, PLANT):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    vector = tree.nodes.new("ShaderNodeVectorMath")
    vector.operation = "MULTIPLY"
    vector.inputs[1].default_value = (
        (0.38, 3.15, 1.0)
        if color == WATER
        else (0.35, 2.0, 1.80)
        if color in (WOOD, DARK, SLAT)
        else (1.0, 1.0, 1.0)
    )
    nodes_noise = tree.nodes.new("ShaderNodeTexNoise")
    nodes_noise.inputs["Scale"].default_value = 4.6 if color == WATER else 18.4
    nodes_noise.inputs["Detail"].default_value = 3.1
    shades = tree.nodes.new("ShaderNodeValToRGB")
    shades.color_ramp.elements[0].color = (*(c * 0.85 for c in rgb), 1)
    shades.color_ramp.elements[1].color = (*(c * 1.14 for c in rgb), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16 if color == WATER else 0.22
    bump.inputs["Distance"].default_value = 0.048 if color == WATER else 0.013
    tree.links.new(coord.outputs["Object"], vector.inputs[0])
    tree.links.new(vector.outputs["Vector"], nodes_noise.inputs["Vector"])
    tree.links.new(nodes_noise.outputs["Fac"], shades.inputs["Fac"])
    tree.links.new(shades.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(nodes_noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], bsdf.inputs["Normal"])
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


def ray_read(scene: BlenderScene, camera: Object, point: Vec3) -> Record:
    xy = world_to_camera_view(scene, camera, Vector(point))
    vector = Vector(point) - camera.location
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        camera.location,
        vector.normalized(),
        distance=vector.length + 0.025,
    )
    return {
        "pixel": native(scene, camera, point),
        "in_frame": 0 < xy.x < 1 and 0 < xy.y < 1 and xy.z > 0,
        "object": obj.name if hit else None,
    }


def shore_clutter(mats: dict[Color, Material]) -> None:
    rng = random.Random(161)
    for color in (WEATHERED, REED, LIGHT_REED):
        mats[color] = material(color)
    for x, y in ((-7.4, -1.22), (6.85, -1.08), (7.45, -1.92), (-9.1, 0.16)):
        for _ in range(13):
            origin = (x + rng.uniform(-0.28, 0.28), y + rng.uniform(-0.24, 0.24), 0.10)
            length = rng.uniform(0.39, 0.82)
            stem = cylinder(
                "Reed stem",
                (origin[0], origin[1], origin[2] + length / 2),
                0.009,
                length,
                mats[REED],
            )
            stem.rotation_euler.x = rng.uniform(-0.27, 0.27)
            stem.rotation_euler.y = rng.uniform(-0.27, 0.27)
            lump = ico(
                "Reed tuft",
                (origin[0], origin[1], origin[2] + length),
                (0.029, 0.032, 0.13),
                mats[LIGHT_REED],
            )
            lump.rotation_euler = stem.rotation_euler
    for x, y in ((-7.5, -2.28), (-8, -2.73), (7.4, -2.71), (7.8, -2.5), (8.25, -2.6)):
        ico(
            "Shore basalt",
            (x, y, 0.13),
            (rng.uniform(0.24, 0.38), 0.30, 0.26),
            mats[WEATHERED],
        )
    for x, y, z in (
        (-5.15, 5.4, 0.52),
        (5.30, 5.9, 0.52),
        (12.9, 17.1, 0.44),
        (-5.3, 18.0, 0.44),
    ):
        cylinder("Mooring pile", (x, y, z / 2 - 0.09), 0.086, z + 0.18, mats[DARK])
        cylinder("Worn pile cap", (x, y, z), 0.099, 0.075, mats[WEATHERED])
    for x, y in ((-4.78, -2.8), (5.1, -2.55)):
        cube(
            "Weathered storage crate",
            (x, y, 0.72),
            (0.54, 0.39, 0.39),
            mats[SLAT],
            0.017,
        )
        cube(
            "Weathered crate lid", (x, y, 0.93), (0.58, 0.44, 0.052), mats[WOOD], 0.012
        )


def set_camera(
    scene: BlenderScene, capture: Capture, role: int, state: Scene
) -> Object:
    eye, aim, scale, width, height = camera_setup(role, state)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
    camera.location = eye
    camera.rotation_euler = (
        (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    )
    if role == 2:
        camera.rotation_euler = (0, 0, 0)
    camera.data.sensor_fit = "VERTICAL"
    camera.data.sensor_height = 24
    if role in (1, 2):
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = scale
    else:
        camera.data.type = "PERSP"
        camera.data.lens = 12 / math.tan(math.radians(scale / 2))
    return camera


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("One boardwalk geometry supplies the photographs and proofs.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.59, 0.76, 0.89, 1)
    background.inputs["Strength"].default_value = 0.68
    light = bpy.data.lights.new("High park daylight", "SUN")
    light.energy = 1.65
    light.angle = math.radians(11)
    sun = bpy.data.objects.new(light.name, light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.32, -0.14, -0.10)

    mats = {color: material(color) for color in (WOOD, SLAT, DARK, WATER)}
    surfaces("Shore and water", terrain(), mats, (0, 0, 0), 0.004)
    surfaces("Boardwalk shelter and landings", structure(), mats, (0, 0, 0), 0.006)
    if preset.background_clutter or request.extra_clutter:
        shore_clutter(mats)

    ramps = {}
    for state in ("primary", "mirror", "low"):
        polygons = []
        ramp(polygons, target(state), SHORE_START[1], COVER_END_Y)
        active = surfaces(f"Exposed ramp {state}", polygons, mats, (0, 0, 0), 0.004)
        active.visible_shadow = False
        active.visible_diffuse = False
        active.visible_glossy = False
        ramps[state] = active
    fleets = {}
    for state in ("primary", "no-overview"):
        fleet = []
        for boat in boats_for(state):
            polygons = []
            canoe(polygons, boat)
            ob = surfaces(
                f"Canoe {boat.letter} {state}", polygons, mats, (0, 0, 0), 0.015
            )
            for face in ob.data.polygons:
                face.use_smooth = len(face.vertices) == 4 and face.normal.z < 0.65
            fleet.append(ob)
        fleets[state] = fleet

    def prepare(capture: Capture) -> BlenderScene:
        role, state = role_for(capture.variant, capture.view.id)
        ramp_state = "primary" if state == "no-overview" else state
        for mode, obj in ramps.items():
            obj.hide_render = obj.hide_viewport = mode != ramp_state
        fleet_state = "no-overview" if state == "no-overview" else "primary"
        for mode, boats in fleets.items():
            for boat in boats:
                boat.hide_render = boat.hide_viewport = mode != fleet_state
        set_camera(scene, capture, role, state)
        return scene

    def inspect(result: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, state = role_for(capture.variant, capture.view.id)
        station = target(state)
        report = {
            "role": role,
            "state": state,
            "device": result.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [scene.render.resolution_x, scene.render.resolution_y],
        }
        if role in (1, 2):
            report["ramp"] = {
                "center_pixels": [
                    native(scene, camera, (x, y, z + 0.04))
                    for x, y, z in (
                        interpolate(station.end, row) for row in (-8, -4.04)
                    )
                ],
                "level_edge": [
                    native(scene, camera, (2, y, 0.765)) for y in (-8, -4.04)
                ],
                "roof_cladding": ray_read(scene, camera, (-1.40, -3.82, 4.913)),
                "roof_vent": ray_read(scene, camera, (-1.4, 2.62, 5.24)),
            }
        if role == 3:
            report["stations"] = [
                {
                    "eye": native(scene, camera, s.eye),
                    "ring_base": native(scene, camera, s.end),
                    "gap_corners": [
                        native(scene, camera, (x, s.screen_y, z))
                        for x in s.gap
                        for z in (s.end[2], s.end[2] + WALL_TOP)
                    ],
                    "deck_side": [
                        native(scene, camera, (s.end[0] + 1.10, s.end[1] + 1.0, z))
                        for z in (0.0, s.end[2])
                    ],
                }
                for s in STATIONS
            ]
            report["boats"] = {
                canoe.letter: [
                    native(scene, camera, endpoint) for endpoint in canoe.endpoints
                ]
                for canoe in boats_for(state)
            }
            report["roof_cladding"] = ray_read(scene, camera, (-1.4, 2.85, 4.913))
            report["roof_vent"] = ray_read(scene, camera, (-1.4, 2.62, 5.24))
            report["covered_ramp"] = [
                ray_read(scene, camera, interpolate(station.end, row))
                for row in (-3, -1, 1.5, 2.9)
            ]
        if role == 6:
            report["oracle"] = {
                canoe.letter: [
                    ray_read(scene, camera, endpoint) for endpoint in canoe.endpoints
                ]
                for canoe in boats_for(state)
            }
        return report

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {"variant": c.capture.variant, "view": c.capture.view.id, **c.findings}
                for c in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
