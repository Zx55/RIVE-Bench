"""Render a furnished park in CPU Cycles and inspect source visibility."""

import math
import random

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
    BEDS,
    BENCHES,
    CLAY,
    GLAZED,
    GROUND,
    RIBBON,
    TRELLISES,
    WOOD,
    WOOD_DARK,
    Color,
    Vec3,
    beds_for,
    camera_setup,
    geometry,
    state_for,
    target_index,
)
from .shapes import FLOWER, LEAF, PALE_STONE, SOIL, STEEL, Surface, bed, bench, trellis

GRASS = (97, 118, 65)
HEDGE = (73, 101, 51)
WALK = (143, 137, 118)
STONE_BORDER = (118, 110, 97)


def linear(channel: int) -> float:
    return (
        (channel / 255 / 12.92)
        if channel <= 10
        else ((channel / 255 + 0.055) / 1.055) ** 2.4
    )


def material(color: Color) -> Material:
    result = bpy.data.materials.new(str(color))
    result.use_nodes = True
    tree = result.node_tree
    shader = tree.nodes.get("Principled BSDF")
    rgb = tuple(map(linear, color))
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = {
        GLAZED: 0.36,
        CLAY: 0.74,
        STEEL: 0.44,
        RIBBON: 0.59,
    }.get(color, 0.84)
    if color in (WOOD, WOOD_DARK, GROUND, PALE_STONE, SOIL, GRASS, WALK, HEDGE):
        coordinate = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 21 if color not in (GRASS, HEDGE) else 13
        noise.inputs["Detail"].default_value = 2.3
        range_map = tree.nodes.new("ShaderNodeValToRGB")
        scale = 0.18 if color != GROUND else 0.10
        range_map.color_ramp.elements[0].color = (
            *(part * (1 - scale) for part in rgb),
            1,
        )
        range_map.color_ramp.elements[1].color = (
            *(part * (1 + scale) for part in rgb),
            1,
        )
        texture = coordinate.outputs["Object"]
        if color in (WOOD, WOOD_DARK):
            streak = tree.nodes.new("ShaderNodeVectorMath")
            streak.operation = "MULTIPLY"
            streak.inputs[1].default_value = (2.6, 1.2, 0.29)
            tree.links.new(texture, streak.inputs[0])
            texture = streak.outputs["Vector"]
        elif color == GROUND:
            split = tree.nodes.new("ShaderNodeSeparateXYZ")
            wrap = tree.nodes.new("ShaderNodeMath")
            wrap.operation = "PINGPONG"
            wrap.inputs[1].default_value = 2.0
            combine = tree.nodes.new("ShaderNodeCombineXYZ")
            tree.links.new(texture, split.inputs[0])
            tree.links.new(split.outputs["X"], wrap.inputs[0])
            tree.links.new(wrap.outputs[0], combine.inputs["X"])
            tree.links.new(split.outputs["Y"], combine.inputs["Y"])
            tree.links.new(split.outputs["Z"], combine.inputs["Z"])
            texture = combine.outputs[0]
        tree.links.new(texture, noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"], range_map.inputs["Fac"])
        tree.links.new(range_map.outputs[0], shader.inputs["Base Color"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.18
        bump.inputs["Distance"].default_value = 0.025
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return result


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


def foliage(
    name: str,
    position: Vec3,
    materials: dict[Color, Material],
    rng: random.Random,
) -> None:
    x, y, h = position
    trunk = cylinder("Park tree trunk", (x, y, h / 2), 0.19, h, materials[WOOD_DARK])
    for side in (-1, 1):
        low = Vector((x, y, h * 0.65))
        high = Vector((x + side * 0.76, y + (side * 0.41), h + 0.23))
        ob = cylinder(
            "Forked tree limb",
            tuple((low + high) / 2),
            0.102,
            (high - low).length,
            materials[WOOD],
        )
        ob.rotation_euler = (high - low).to_track_quat("Z", "Y").to_euler()
    trunk.rotation_euler.y = 0.03
    palette = (LEAF, HEDGE, GRASS, (115, 130, 58), (131, 139, 66))
    for i in range(30):
        theta = rng.uniform(0, math.tau)
        r = rng.random() * 1.42
        crown_z = h + rng.uniform(-0.57, 1.34)
        tint = palette[i % len(palette)]
        if tint not in materials:
            materials[tint] = material(tint)
        size = rng.uniform(0.35, 0.77)
        ico(
            name,
            (x + r * math.cos(theta), y + r * math.sin(theta), crown_z),
            (size, size * 1.07, size * 0.76),
            materials[tint],
        )


def garden_ground(mats: dict[Color, Material], dressed: bool) -> None:
    for color in (GRASS, HEDGE, WALK, GROUND, STONE_BORDER):
        mats[color] = material(color)
    cube("Park grass", (0, 3.5, -0.065), (68, 64, 0.10), mats[GRASS], 0)
    cube(
        "Sand-set aggregate court",
        (0, 0.0, -0.006),
        (17.2, 13.67, 0.012),
        mats[GROUND],
        0,
    )
    cube("Walk mortar", (0, 7.32, 0.003), (25, 1.49, 0.018), mats[STONE_BORDER], 0)
    for i in range(50):
        x = -12.25 + 0.50 * i
        cube(
            "Walk paving slab",
            (x, 7.32, 0.016),
            (0.477, 1.48, 0.035),
            mats[WALK],
            0.012,
        )

    cube("Trimmed beech hedge", (0, 10.0, 1.14), (31.8, 0.70, 2.28), mats[HEDGE], 0.15)
    if not dressed:
        return

    rng = random.Random(118)
    swatches = (HEDGE, (85, 111, 58), (75, 100, 48), (90, 115, 65))
    for color in swatches:
        if color not in mats:
            mats[color] = material(color)
    for i in range(19):
        px = -1.875 + i * 0.21
        dy = rng.uniform(-0.28, 0.24)
        z = rng.uniform(2.14, 2.36)
        size = rng.uniform(0.17, 0.31)
        tint = mats[swatches[i % len(swatches)]]
        for bay in range(-3, 4):
            ico(
                "Natural hedge leaf mass",
                (px + 4 * bay, 10.0 + dy, z),
                (size * 1.1, 0.33, size),
                tint,
            )
    for i in range(48):
        px = -1.94 + 3.9 * rng.random()
        z = 0.22 + 1.96 * rng.random()
        size = rng.uniform(0.16, 0.27)
        tint = mats[swatches[i % len(swatches)]]
        for bay in range(-3, 4):
            ico(
                "Hedge face leaf mass",
                (px + 4 * bay, 9.66, z),
                (size, 0.11, size),
                tint,
            )

    for center in (
        (-9.8, -0.8, 3.85),
        (9.9, 1.8, 4.2),
        (-15.9, 12.5, 3.95),
        (16.5, 14, 4.2),
    ):
        foliage("Ginkgo foliage", center, mats, rng)

    for y in (-3.5, -2.88, -2.26):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=28,
            minor_segments=9,
            location=(-8.04, y, 0.45),
            rotation=(math.pi / 2, 0, 0),
            major_radius=0.40,
            minor_radius=0.038,
        )
        ring = bpy.context.object
        ring.name = "Bicycle parking ring"
        ring.scale = (0.88, 0.93, 1.0)
        ring.data.materials.append(mats[STEEL])
    cylinder("Park litter bin", (7.88, -2.16, 0.44), 0.31, 0.88, mats[STEEL])
    cylinder("Bin lid", (7.88, -2.16, 0.89), 0.34, 0.07, mats[WOOD_DARK])

    for i in range(44):
        side = -1 if i % 2 else 1
        x = side * rng.uniform(7.78, 8.61)
        y = rng.uniform(-5.7, 2.65)
        size = rng.uniform(0.025, 0.054)
        leaf = ico(
            "Fallen ginkgo leaf",
            (x, y, 0.008),
            (size, size * 0.63, 0.006),
            mats[FLOWER[0]],
        )
        leaf.rotation_euler.z = rng.uniform(0, math.tau)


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


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The park camera pool and layout differ.")
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.68, 0.76, 0.86, 1)
    background.inputs["Strength"].default_value = 0.65
    sun = bpy.data.lights.new("Late morning sun", "SUN")
    sun.energy = 1.64
    sun.angle = math.radians(12)
    sun_obj = bpy.data.objects.new(sun.name, sun)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (0.29, -0.064, -0.06)

    mats = {color: material(color) for color in (WOOD, WOOD_DARK, STEEL, *FLOWER)}
    banners = []
    for index, arch in enumerate(TRELLISES):
        x, y = arch.center
        polys = []
        trellis(polys, arch, True)
        body_polys = [(poly, color) for poly, color in polys if color != RIBBON]
        bow_polys = [(poly, color) for poly, color in polys if color == RIBBON]
        surfaces(f"Trellis {index + 1}", body_polys, mats, (x, y, 0))
        banner = surfaces(f"Red bow {index + 1}", bow_polys, mats, (x, y, 0), 0)
        banner.visible_diffuse = False
        banner.visible_glossy = False
        banner.visible_transmission = False
        banner.visible_shadow = False
        banners.append(banner)
    for place in BENCHES:
        polys = []
        bench(polys, place)
        x, y = place.front_center
        surfaces(f"Bench {place.letter}", polys, mats, (x, y, 0))
    flower_beds = []
    for index, plant in enumerate(BEDS):
        polys = []
        bed(polys, plant)
        x, y = plant.center
        flower_beds.append(surfaces(f"Flower bed {index + 1}", polys, mats, (x, y, 0)))
    garden_ground(mats, preset.background_clutter or request.extra_clutter)

    def prepare(capture: Capture) -> BlenderScene:
        role, state = state_for(capture.variant, capture.view.id)
        for index, flag in enumerate(banners):
            flag.hide_render = flag.hide_viewport = index != target_index(state)
        flower_beds[0].hide_render = flower_beds[0].hide_viewport = state == "geometry"

        pos, aim, vertical_fov, width, height = camera_setup(role, state)
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        camera = scene.objects.get(capture.view.name)
        if camera is None:
            camera = blender.perspective(pos, aim, 1)
            camera.name = capture.view.name
        camera.location = pos
        camera.rotation_euler = (
            (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        )
        camera.data.sensor_fit = "VERTICAL"
        camera.data.sensor_height = 24.0
        camera.data.lens = 12.0 / math.tan(math.radians(vertical_fov / 2))
        return scene

    def inspect(
        evaluated_scene: BlenderScene, camera: Object, capture: Capture
    ) -> Record:
        role, state = state_for(capture.variant, capture.view.id)
        target = target_index(state)
        arch_x, arch_y = TRELLISES[target].center
        found: Record = {
            "role": role,
            "state": state,
            "device": evaluated_scene.cycles.device,
            "dimensions": [scene.render.resolution_x, scene.render.resolution_y],
            "active_trellis": target,
            "bow": ray_read(scene, camera, (arch_x, arch_y - 0.428, 2.415)),
            "target_pots": [
                ray_read(scene, camera, (arch_x + side * 1.54, arch_y - 0.34, 0.3))
                for side in (-1, 1)
            ],
        }
        if role == 3:
            found["overview"] = {
                "pots": [
                    [
                        native(scene, camera, (a.x + side * 1.54, 4.66, 0.37))
                        for side in (-1, 1)
                    ]
                    for a in TRELLISES
                ],
                "bench_feet": [
                    [
                        native(
                            scene,
                            camera,
                            (b.x + side * 0.67, b.front_center[1] - 0.06, 0),
                        )
                        for side in (-1, 1)
                    ]
                    for b in BENCHES
                ],
                "arch_feet": [
                    [
                        native(scene, camera, (a.x + side * 1.12, a.center[1], 0))
                        for side in (-1, 1)
                    ]
                    for a in TRELLISES
                ],
                "bed_corners": [
                    [
                        native(scene, camera, (x, y, 0))
                        for x, y in (
                            (b.west, b.south),
                            (b.east, b.south),
                            (b.east, b.north),
                            (b.west, b.north),
                        )
                    ]
                    for b in beds_for(state)
                ],
                "start_centers": [
                    native(scene, camera, (*b.front_center, 0)) for b in BENCHES
                ],
                "finish_centers": [
                    native(scene, camera, (*a.center, 0)) for a in TRELLISES
                ],
            }
        return found

    def finish(_root: object, rendered: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    **row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
