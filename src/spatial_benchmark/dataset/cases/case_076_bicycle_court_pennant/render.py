"""Native CPU path-traced storefront reflection and exterior sign elevation."""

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
    DATUM,
    FAR_POST,
    MIRROR_APERTURE,
    NEAR_POST,
    Color,
    Vec3,
    camera_setup,
    geometry,
    post,
    role_for,
    signs,
    tip,
)
from .shapes import (
    CLOTH,
    GROUND,
    IRON,
    OLIVE,
    PLASTER,
    RED,
    SLATE,
    STONE,
    WOOD,
    Surface,
    basket,
    bike_plaque,
    box,
    pennant,
    planter,
    sign,
    streetside,
    support,
    tether,
)

CLAY = (151, 101, 68)
LEAVES = (92, 126, 71)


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
    shader.inputs["Roughness"].default_value = 0.58 if color in (IRON, RED) else 0.81
    if color == RED:
        shader.inputs["Emission Color"].default_value = (*rgb, 1)
        shader.inputs["Emission Strength"].default_value = 0.45
    if color not in (GROUND, STONE, PLASTER, WOOD, CLOTH):
        return result

    coord = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18
    noise.inputs["Detail"].default_value = 2.5
    shades = tree.nodes.new("ShaderNodeValToRGB")
    shades.color_ramp.elements[0].color = (*(c * 0.85 for c in rgb), 1)
    shades.color_ramp.elements[1].color = (*(c * 1.13 for c in rgb), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.019
    tree.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], shades.inputs["Fac"])
    tree.links.new(shades.outputs["Color"], shader.inputs["Base Color"])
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


def mirror() -> Object:
    left, right, low, high = MIRROR_APERTURE
    vertices = ((left, 0, low), (right, 0, low), (right, 0, high), (left, 0, high))
    mesh = bpy.data.meshes.new("Finite clear mirror pane")
    mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
    mesh.update()
    pane = bpy.data.objects.new("Storefront reflection pane", mesh)
    bpy.context.collection.objects.link(pane)
    glass = blender.material(
        "Silver-gray window reflection", (0.92, 0.96, 0.98), shader="mirror"
    )
    mesh.materials.append(glass)
    return pane


def dress(mats: dict[Color, Material]) -> None:
    rng = random.Random(484)
    for value in (LEAVES, CLAY):
        mats[value] = material(value)
    for x, y in ((-4.8, -0.50), (4.3, -0.96), (-5.17, -8.4)):
        for number in range(12):
            a = number * 2.4
            scale = rng.uniform(0.075, 0.18)
            h = rng.uniform(0.49, 0.85)
            fragment = ico(
                "Potted sidewalk leaves",
                (x + 0.21 * math.cos(a), y + 0.20 * math.sin(a), h),
                (scale, scale * 0.76, scale * 1.16),
                mats[LEAVES],
            )
            fragment.rotation_euler.z = a
    for x in (3.04, 4.16):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=38,
            minor_segments=8,
            location=(x - 7.69, -1.18, 0.38),
            rotation=(math.pi / 2, 0, 0),
            major_radius=0.31,
            minor_radius=0.025,
        )
        wheel = bpy.context.object
        wheel.name = "Bicycle rubber wheel"
        wheel.data.materials.append(mats[IRON])
    for x, y in ((4.92, -1.58), (11.92, -1.65)):
        cube(
            "Walkway newspaper box", (x, y, 0.34), (0.31, 0.33, 0.66), mats[CLAY], 0.012
        )


def camera_for(scene: BlenderScene, capture: Capture, role: int) -> Object:
    eye, aim, framing, width, height = camera_setup(role)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.objects.get(capture.view.name)
    if camera is None:
        camera = blender.perspective(eye, aim, 1)
        camera.name = capture.view.name
    camera.data.sensor_fit = "VERTICAL"
    camera.data.sensor_height = 24
    if role == 3:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = framing
    else:
        camera.data.type = "PERSP"
        camera.data.lens = 12 / math.tan(math.radians(framing / 2))
    return camera


def first_hit(scene: BlenderScene, source: Vector, target: Vector) -> str | None:
    segment = target - source
    ok, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        source,
        segment.normalized(),
        distance=segment.length + 0.022,
    )
    return obj.name if ok else None


def reflected_witness(
    scene: BlenderScene,
    camera: Object,
    target: Vec3,
) -> Record:
    actual = Vector(target)
    image_point = Vector((target[0], -target[1], target[2]))
    camera_position = camera.location
    ground_ray = image_point - camera_position
    window = camera_position - ground_ray * camera_position.y / ground_ray.y
    outgoing = (actual - window).normalized()
    return {
        "native": native(scene, camera, tuple(image_point)),
        "bounce_mm": [round(coord * 1000, 2) for coord in window],
        "first_hit": first_hit(scene, camera_position, window),
        "last_hit": first_hit(scene, window + outgoing * 0.013, actual),
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The shutter, reflection and source figures use the fixed court geometry."
        )
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.68, 0.78, 0.88, 1)
    sky.inputs["Strength"].default_value = 0.74
    light = bpy.data.lights.new("Morning street light", "SUN")
    light.energy = 1.72
    light.angle = math.radians(13)
    sun = bpy.data.objects.new(light.name, light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (0.19, -0.16, -0.055)

    mats = {color: material(color) for color in (GROUND, STONE, PLASTER, WOOD, IRON)}
    street: list[Surface] = []
    streetside(street)
    bike_plaque(street)
    basket(street)
    box(street, (-0.15, -11.1, 2.19), (6.20, 0.16, 4.37), (186, 187, 175))
    for x, y in ((-4.8, -0.5), (4.3, -0.96), (-5.17, -8.4)):
        planter(street, x, y)
    surfaces("Court paving, frontage and basket", street, mats, (0, 0, 0), 0.005)
    mirror()
    for owner, coordinates, color in (
        ("Near support", NEAR_POST, OLIVE),
        ("Far support", FAR_POST, SLATE),
    ):
        post_mesh = []
        support(post_mesh, coordinates, color)
        surfaces(owner, post_mesh, mats, coordinates, 0.006)
    if preset.background_clutter or request.extra_clutter:
        dress(mats)

    flags = {}
    for state in ("primary", "near-post", "low-tip"):
        mesh = []
        pennant(mesh, state)
        ob = surfaces(f"Red pennant {state}", mesh, mats, tip(state), 0)
        ob.visible_diffuse = False
        ob.visible_shadow = False
        flags[state] = ob
    lines = {}
    for state in ("primary", "near-post"):
        mesh = []
        tether(mesh, state)
        ob = surfaces(f"Pavement tether {state}", mesh, mats, post(state), 0.002)
        ob.visible_diffuse = False
        ob.visible_shadow = False
        lines[state] = ob
    sign_sets = {}
    for state in ("primary", "blue-sign-up"):
        sign_sets[state] = []
        for face in signs(state):
            mesh = []
            sign(mesh, face)
            obj = surfaces(
                f"Shop sign {face.letter} {state}", mesh, mats, (face.x, 0, 0), 0.006
            )
            obj.visible_shadow = False
            obj.visible_diffuse = False
            sign_sets[state].append(obj)

    def prepare(capture: Capture) -> BlenderScene:
        role, state = role_for(capture.variant, capture.view.id)
        flag_state = "primary" if state == "blue-sign-up" else state
        tether_state = "near-post" if state == "near-post" else "primary"
        for key, ob in flags.items():
            ob.hide_render = ob.hide_viewport = key != flag_state
        for key, ob in lines.items():
            ob.hide_render = ob.hide_viewport = key != tether_state
        face_state = "blue-sign-up" if state == "blue-sign-up" else "primary"
        for key, faces in sign_sets.items():
            for obj in faces:
                obj.hide_render = obj.hide_viewport = key != face_state
        camera_for(scene, capture, role)
        return scene

    def inspect(result: BlenderScene, camera: Object, capture: Capture) -> Record:
        role, state = role_for(capture.variant, capture.view.id)
        x, y, z = tip(state)
        row: Record = {
            "role": role,
            "state": state,
            "device": result.cycles.device,
            "camera_type": camera.data.type,
            "native_size": [scene.render.resolution_x, scene.render.resolution_y],
            "direct_tip": rays(scene, camera, (x, y, z + 0.024)),
        }
        if role == 1:
            row["reflection"] = reflected_witness(scene, camera, (x, y, z + 0.13))
            row["reflected_tip_pixel"] = native(scene, camera, (x, -y, z))
            row["reflected_bands"] = {
                key: [
                    reflected_witness(scene, camera, (p[0], p[1] + 0.15, h))
                    for h, _ in DATUM
                ]
                for key, p in (("near", NEAR_POST), ("far", FAR_POST))
            }
        if role == 2:
            x0, y0, _ = post(state)
            row["tether_ray"] = rays(scene, camera, (x0 - 0.155, y0 - 0.088, 0.74))
        if role == 3:
            row["sign_edges"] = {
                face.letter: native(scene, camera, (face.x, -0.785, face.bottom))
                for face in signs(state)
            }
            row["facing_bands"] = [
                native(scene, camera, (4.21, -0.16, h)) for h, _ in DATUM
            ]
        return row

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {"variant": c.capture.variant, "view": c.capture.view.id, **c.findings}
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
