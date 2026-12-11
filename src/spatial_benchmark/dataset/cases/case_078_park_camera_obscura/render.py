"""Render the park camera obscura and record its straight light paths."""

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
    BAND_MM,
    HOLES,
    LAMP_Z,
    RAIL_X,
    SCREEN_DEPTH_MM,
    Color,
    Mode,
    Vec3,
    amber,
    camera_setup,
    geometry,
    projected,
    role_for,
    targets,
)
from .shapes import (
    AMBER_TEST,
    COPPER,
    IRON,
    PAVING,
    ROOF,
    SCREEN,
    TURQUOISE,
    WALL,
    WALNUT,
    Surface,
    aperture_wall,
    booth,
    cart,
    fixture,
    porch,
    spot_profile,
    tracing_screen,
    yard,
)

SPOT_PALETTE = ((223, 163, 62), AMBER_TEST, (255, 240, 160))
CLAY = (140, 98, 74)
LEAF = (65, 108, 57)
DARK_LEAF = (58, 88, 57)


def is_paving(color: Color) -> bool:
    return len({a - b for a, b in zip(color, PAVING, strict=True)}) == 1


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
        0.6 if color in (IRON, COPPER, TURQUOISE) else 0.83
    )
    if color in (IRON, COPPER, TURQUOISE):
        bsdf.inputs["Metallic"].default_value = 0.17

    if color in SPOT_PALETTE:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.4
        return mat
    if color not in (PAVING, WALL, WALNUT, ROOF, SCREEN) and not is_paving(color):
        return mat

    coord = tree.nodes.new("ShaderNodeTexCoord")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = (
        22 if color == PAVING or is_paving(color) else 14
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
    rng = random.Random(609)
    for color in (WALNUT, IRON, LEAF, DARK_LEAF, CLAY, WALL):
        mats[color] = material(color)
    for x, y, span in (
        (-4.12, 3.15, 1.24),
        (4.13, 2.90, 1.35),
        (-4.04, 8.71, 1.48),
        (4.18, 8.90, 1.32),
    ):
        cube("Park planter", (x, y, 0.24), (0.48, span, 0.49), mats[CLAY], 0.045)
        for _ in range(11):
            ico(
                "Park planter foliage",
                (
                    x + rng.uniform(-0.16, 0.16),
                    y + rng.uniform(-span * 0.40, span * 0.40),
                    rng.uniform(0.49, 0.83),
                ),
                (
                    rng.uniform(0.10, 0.18),
                    rng.uniform(0.11, 0.21),
                    rng.uniform(0.11, 0.22),
                ),
                mats[LEAF if rng.random() < 0.55 else DARK_LEAF],
            )
    x, y = -3.52, 7.48
    for dx in (-0.07, 0.07):
        cube(
            "Slatted park bench",
            (x + dx, y, 0.49),
            (0.102, 1.31, 0.065),
            mats[WALNUT],
            0.012,
        )
    for dy in (-0.48, 0.48):
        cube(
            "Park bench cast foot",
            (x, y + dy, 0.24),
            (0.35, 0.077, 0.48),
            mats[IRON],
            0.013,
        )
    cube(
        "Raked park bench back",
        (x - 0.18, y, 0.79),
        (0.072, 1.31, 0.34),
        mats[WALNUT],
        0.018,
    )
    cube(
        "Booth floor threshold",
        (0, -5.46, 0.041),
        (4.78, 0.104, 0.069),
        mats[WALNUT],
        0.009,
    )
    for x in (-2.23, 2.23):
        cube(
            "Old booth ceiling joist",
            (x, -3.7, 3.04),
            (0.14, 3.47, 0.17),
            mats[WALNUT],
            0.018,
        )


def clean_hidden_shapes(obj: Object) -> Object:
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


def point_at(lamp: Vec3, aperture: Vec3, y: float) -> Vector:
    source = Vector(lamp)
    hole = Vector(aperture)
    at = (y - hole.y) / (source.y - hole.y)
    return hole + (source - hole) * at


def light_paths(scene: BlenderScene, state: Mode) -> list[Record]:
    coords = []
    opening = HOLES[state] / 1000
    depsgraph = bpy.context.evaluated_depsgraph_get()
    # Pass from a small circle of emitting points through a smaller concentric
    # aperture witness circle. The ideal radius envelope remains conservative.
    edge_samples = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    for lamp in (amber(state), *targets(state)):
        hits = []
        for ax, az in edge_samples:
            for lx, lz in edge_samples:
                origin = (
                    lamp.x / 1000 + 0.040 * lx,
                    lamp.depth / 1000,
                    LAMP_Z + 0.040 * lz,
                )
                aperture = (opening + 0.006 * ax, 0, LAMP_Z + 0.006 * az)
                direction = (Vector(aperture) - Vector(origin)).normalized()
                start = Vector(origin) + direction * 0.26
                spot = point_at(origin, aperture, -SCREEN_DEPTH_MM / 1000)
                distance = (spot - start).length
                found, location, _, _, obj, _ = scene.ray_cast(
                    depsgraph, start, direction, distance=distance + 0.012
                )
                hits.append(
                    {
                        "hit": obj.name if found else None,
                        "on_screen_mm": [
                            round(location.x * 1000, 3),
                            round(location.z * 1000, 3),
                        ]
                        if found
                        else None,
                        "expected_mm": [
                            round(spot.x * 1000, 3),
                            round(spot.z * 1000, 3),
                        ],
                    }
                )
        coords.append({"lamp": lamp.letter, "samples": hits})
    return coords


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The calibrated lamps and modeled screen do not describe the same world."
        )
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    light = scene.world.node_tree.nodes.get("Background")
    light.inputs["Color"].default_value = (0.72, 0.83, 0.90, 1)
    light.inputs["Strength"].default_value = 0.88
    sun = bpy.data.lights.new("Obscura park daylight", "SUN")
    sun.energy = 1.53
    sun.angle = math.radians(16)
    lamp = bpy.data.objects.new(sun.name, sun)
    bpy.context.collection.objects.link(lamp)
    lamp.rotation_euler = (0.34, -0.11, 0.18)
    interior = bpy.data.lights.new("Soft booth visitor light", "AREA")
    interior.energy = 75
    interior.shape = "RECTANGLE"
    interior.size = 3.3
    interior.size_y = 2.0
    source = bpy.data.objects.new(interior.name, interior)
    bpy.context.collection.objects.link(source)
    source.location = (0, -4.52, 2.83)
    source.rotation_euler = (0.53, 0, 0)

    mats: dict[Color, Material] = {}
    for name, make in (
        ("Paved park with 1 m joints", yard),
        ("Booth and its two registration rails", booth),
        ("Porch roof and uprights", porch),
        ("Translucent receiving screen", tracing_screen),
        ("Amber spare on wheeled cart", cart),
    ):
        parts = []
        make(parts)
        surfaces(name, parts, mats, (0, 0, 0), 0.003 if make != tracing_screen else 0)
    if request.extra_clutter or preset.background_clutter:
        park_dressing(mats)

    stage_objects = {}
    for stage in ("primary", "other-hole", "shifted-amber", "target-relocated"):
        objects = []
        source = amber(stage)
        x = HOLES[stage] / 1000
        parts = []
        aperture_wall(parts, x)
        objects.append(
            surfaces(
                "Thin apertured front plate " + str(x), parts, mats, (0, 0, LAMP_Z), 0
            )
        )
        parts = []
        spot = float(projected(HOLES[stage], source)) / 1000
        spot_profile(parts, spot)
        objects.append(
            surfaces("Computed amber exposure", parts, mats, (spot, -2.4, LAMP_Z), 0)
        )
        for light in (source, *targets(stage)):
            parts = []
            fixture(parts, light, light == source)
            name = (
                "Fixed amber test lamp"
                if light == source
                else "Fixed target lamp " + light.letter
            )
            objects.append(
                surfaces(
                    name, parts, mats, (light.x / 1000, light.depth / 1000, 0), 0.003
                )
            )
        stage_objects[stage] = [clean_hidden_shapes(obj) for obj in objects]

    def prepare(capture: Capture) -> BlenderScene:
        role, stage = role_for(capture.variant, capture.view.id)
        for key, objects in stage_objects.items():
            for obj in objects:
                obj.hide_render = obj.hide_viewport = key != stage or (
                    obj.name.startswith("Computed amber exposure") and role != 1
                )
        camera_for(scene, capture, role)
        return scene

    def inspect(world: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, stage = role_for(capture.variant, capture.view.id)
        found: Record = {
            "role": role,
            "state": stage,
            "device": world.cycles.device,
            "camera_type": camera.data.type,
            "dimensions": [world.render.resolution_x, world.render.resolution_y],
        }
        if role == 1:
            x = float(projected(HOLES[stage], amber(stage))) / 1000
            found |= {
                "spot": rays(world, camera, (x, -2.403, LAMP_Z)),
                "inside_edges": [
                    native(world, camera, (edge / 1000, -2.43, LAMP_Z))
                    for edge in BAND_MM
                ],
                "rail_centers": [
                    rays(world, camera, (xx, -2.564, 1.61)) for xx in RAIL_X
                ],
                "paths": light_paths(world, stage),
            }
        if role in (2, 3):
            found["rail_centers"] = [
                rays(world, camera, (xx, 0.37, 0.245)) for xx in RAIL_X
            ]
            found["wall_datum"] = native(world, camera, (0, 0, LAMP_Z))
            source = amber(stage)
            found["fixed_amber"] = rays(
                world, camera, (source.x / 1000, source.depth / 1000, 2.001)
            )
        if role == 3:
            found["targets"] = {
                fixture.letter: rays(
                    world, camera, (fixture.x / 1000, fixture.depth / 1000, 2.001)
                )
                for fixture in targets(stage)
            }
        return found

    def finish(_where: Path, records: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": record.capture.variant,
                    "view": record.capture.view.id,
                    **record.findings,
                }
                for record in records
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
