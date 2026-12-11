"""Render the arcade paths and capture the native exit and route measurements."""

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
    ENTRANCE_X,
    ENTRY_LOW,
    ENTRY_Y,
    EXIT_HIGH,
    FOUNTAIN,
    LANDINGS,
    RIM_RADIUS_MM,
    SHIFT_Y,
    WALKS,
    Color,
    State,
    Vec2,
    Vec3,
    camera_setup,
    entrance_high,
    geometry,
    landing_of_low,
    path,
    role_for,
)
from .shapes import (
    BRICK,
    BRONZE,
    GROUND,
    RAIL_WOOD,
    ROOF,
    STONE,
    STONE_LITE,
    STONE_SHADE,
    Surface,
    arcade_shell,
    exits,
    fountain,
    interior_decks,
    park_paving,
    stripe,
    walk_mesh,
)

IRON = (62, 70, 63)
CLAY = (151, 110, 86)
LEAF = (67, 99, 55)
OLIVE = (97, 113, 64)


def is_paving(color: Color) -> bool:
    return len({a - b for a, b in zip(color, GROUND, strict=True)}) == 1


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
    bsdf.inputs["Roughness"].default_value = 0.6 if color in (BRONZE, IRON) else 0.83
    if color in (BRONZE, IRON):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color not in (
        GROUND,
        STONE,
        STONE_LITE,
        STONE_SHADE,
        RAIL_WOOD,
        ROOF,
        BRICK,
    ) and not is_paving(color):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = (
        22 if color == GROUND or is_paving(color) else 14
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


def square_patch(
    scene: BlenderScene, camera: Object, x: float, y: float
) -> list[Record]:
    return [
        rays(scene, camera, (x + dx, y + dy, 0))
        for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
    ]


def dressed_park(mats: dict[Color, Material]) -> None:
    rng = random.Random(936)
    for color in (STONE, STONE_LITE, STONE_SHADE, IRON, LEAF, OLIVE, CLAY, RAIL_WOOD):
        mats[color] = material(color)
    for x in (-4.75, 0, 4.75):
        cube(
            "Arcade entrance belt course",
            (x, ENTRY_Y - 0.37, 4.68),
            (3.35, 0.18, 0.17),
            mats[STONE_LITE],
            0.016,
        )
    for x, y in (
        (-6.90, -10.44),
        (6.65, -10.52),
        (-6.89, 2.62),
        (7.01, 2.58),
        (-6.84, 8.67),
        (6.83, 8.87),
    ):
        cube(
            "Garden bed brick curb", (x, y, 0.16), (0.80, 0.91, 0.32), mats[CLAY], 0.062
        )
        for _ in range(10):
            ico(
                "Unrelated planted border",
                (
                    x + rng.uniform(-0.26, 0.26),
                    y + rng.uniform(-0.34, 0.34),
                    rng.uniform(0.31, 0.67),
                ),
                (
                    rng.uniform(0.13, 0.28),
                    rng.uniform(0.14, 0.30),
                    rng.uniform(0.11, 0.20),
                ),
                mats[rng.choice((LEAF, OLIVE))],
            )
    for x in (-4.75, 4.75):
        cube("Plaza lamp base", (x, 8.81, 0.14), (0.44, 0.43, 0.29), mats[STONE], 0.03)
        cube(
            "Plaza lamp post", (x, 8.81, 1.63), (0.065, 0.065, 3.05), mats[IRON], 0.008
        )
        cube(
            "Plaza lamp shade",
            (x, 8.81, 3.21),
            (0.28, 0.28, 0.26),
            mats[STONE_LITE],
            0.022,
        )
        cube("Plaza lamp cap", (x, 8.81, 3.38), (0.37, 0.37, 0.14), mats[IRON], 0.018)


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> None:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        if role == 3:
            camera = blender.perspective(eye, (aim[0], aim[1] + 0.001, aim[2]), 1)
            camera.rotation_euler = (0, 0, 0)
        else:
            camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24
        if role == 3:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = framing
        else:
            camera.data.lens = 12 / math.tan(math.radians(framing / 2))


def neutral_effects(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    return obj


def landing_features(scene: BlenderScene, camera: Object) -> list[Record]:
    return [
        {
            "center": rays(scene, camera, (x, y, 0.098)),
            "cap_rays": [
                rays(scene, camera, (x + dx, y + 0.203, 0.085)) for dx in (-0.47, 0.39)
            ],
        }
        for x, y in LANDINGS
    ]


def at_fraction(a: Vec2, b: Vec2, u: float) -> Vec2:
    return tuple((1 - u) * x + u * y for x, y in zip(a, b, strict=True))


def route_features(
    scene: BlenderScene, camera: Object, state: State
) -> dict[str, Record]:
    result = {}
    for walk in WALKS:
        points = path(state, walk)
        rendered = []
        lengths = []
        for ix, (a, b) in enumerate(zip(points[:-1], points[1:], strict=True)):
            length = math.dist(a, b)
            lengths.append(length)
            if ix == len(points) - 2:
                cut = at_fraction(a, b, 1 - (RIM_RADIUS_MM + 0.0) / 1000 / length)
                inset = at_fraction(a, b, 1 - (RIM_RADIUS_MM - 15) / 1000 / length)
                a_path = at_fraction(a, cut, 0.50)
            else:
                a_path = at_fraction(a, b, 0.50)
            rendered.append(rays(scene, camera, (*a_path, 0.033)))
        x, y = walk.turn
        bench_x = x + (-0.76 if walk.endpoint == 0 else 0.76)
        result[walk.mark] = {
            "bench": rays(scene, camera, (bench_x, y + 0.015, 0.430)),
            "points": [native(scene, camera, (*p, 0.033)) for p in points],
            "center_samples": rendered,
            "length_m": round(sum(lengths), 6),
            "cutback_point": native(scene, camera, (*cut, 0.065)),
            "rim_check": rays(scene, camera, (*inset, 0.069)),
        }
    return result


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The shortest path layout differs from the photographed arcade."
        )
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.69, 0.79, 0.91, 1)
    sky.inputs["Strength"].default_value = 0.88
    light = bpy.data.lights.new("Garden arcade daylight", "SUN")
    light.energy = 1.5
    light.angle = math.radians(15)
    sun = bpy.data.objects.new(light.name, light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.31, -0.08, 0.14)
    mats: dict[Color, Material] = {}
    for name, make, z in (
        ("One-meter paver field", park_paving, 0),
        ("Stationary arcade and both landing patterns", arcade_shell, 0),
        ("Round fountain threshold", fountain, 0),
    ):
        parts = []
        make(parts)
        surfaces(name, parts, mats, (0, 0, z), 0.003)
    if request.extra_clutter or preset.background_clutter:
        dressed_park(mats)
    stages = {}
    for name, make, variant in (
        ("Doorway stripe", stripe, "changed-stripe"),
        ("Rear staircase and low exit", exits, "changed-junction"),
        ("Hidden and separated decks", interior_decks, "changed-junction"),
        ("Marked brick walks and benches", walk_mesh, "detoured-walk"),
    ):
        for mode in ("primary", variant):
            parts = []
            make(parts, mode)
            obj = surfaces(
                name + " " + mode,
                parts,
                mats,
                (0, 0, 0),
                0.002 if make != stripe else 0,
            )
            stages[name, mode] = (neutral_effects(obj), variant)

    def prepare(capture: Capture) -> BlenderScene:
        role, mode = role_for(capture.variant, capture.view.id)
        for (_, shape_state), (obj, active) in stages.items():
            use = mode if mode == active else "primary"
            obj.hide_render = obj.hide_viewport = shape_state != use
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
        if role == 1:
            data["entrance_candidates"] = [
                rays(world, camera, (x - 1.09, ENTRY_Y - 0.389, height + 1.13))
                for x, height in zip(ENTRANCE_X, (EXIT_HIGH, ENTRY_LOW), strict=True)
            ]
            high = entrance_high(mode)
            data["active_stripe"] = data["entrance_candidates"][0 if high else 1]
        if role in (2, 3):
            data["landings"] = landing_features(world, camera)
        if role == 2:
            data["low_landing"] = landing_of_low(mode)
            data["mid_stair_candidates"] = [
                rays(world, camera, (x, -1.878, 1.24)) for x, _ in LANDINGS
            ]
            data["stair_noses"] = [
                native(
                    world,
                    camera,
                    (
                        LANDINGS[1 - landing_of_low(mode)][0],
                        -3.60 + k * 0.246 + 0.118,
                        EXIT_HIGH * (14 - k) / 14,
                    ),
                )
                for k in range(4, 11)
            ]
        if role == 3:
            data["routes"] = route_features(world, camera, mode)
            data["paving_cell"] = square_patch(world, camera, -1, 3 + SHIFT_Y)
            data["fountain"] = rays(world, camera, (*FOUNTAIN, 0.670))
        return data

    def finish(_where: Path, records: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    **row.findings,
                }
                for row in records
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
