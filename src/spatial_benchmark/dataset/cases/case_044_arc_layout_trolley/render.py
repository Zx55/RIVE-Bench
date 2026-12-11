"""Render the workshop trolley and its stationary floor targets in CPU Cycles."""

from math import atan, pi
from pathlib import Path

from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import CAMERAS, state_for

XYZ = tuple[float, float, float]
COLORS = {
    "concrete": (0.36, 0.35, 0.31),
    "joints": (0.11, 0.112, 0.104),
    "wall": (0.51, 0.47, 0.38),
    "skirting": (0.23, 0.229, 0.201),
    "oak": (0.30, 0.157, 0.076),
    "plywood": (0.36, 0.225, 0.119),
    "steel": (0.078, 0.110, 0.118),
    "dark_steel": (0.042, 0.062, 0.065),
    "zinc": (0.40, 0.45, 0.433),
    "bronze": (0.49, 0.295, 0.077),
    "shaft": (0.61, 0.382, 0.112),
    "bumper": (0.095, 0.275, 0.248),
    "rust_stop": (0.47, 0.16, 0.062),
    "ink": (0.86, 0.85, 0.75),
    "rubber": (0.032, 0.036, 0.033),
    "sidewall": (0.096, 0.110, 0.101),
    "green": (0.073, 0.318, 0.156),
    "A": (0.45, 0.086, 0.054),
    "B": (0.038, 0.24, 0.31),
    "C": (0.50, 0.323, 0.065),
    "D": (0.268, 0.123, 0.325),
}
SHAFT_TIP = 0.265
WHEEL_RADIUS = 0.190
SPINE_SCREWS = (-0.99, -0.49, 0.15, 0.45, 1.07)


def rough_material(name: str, color: tuple[float, float, float]) -> Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = (
        0.54 if name in {"zinc", "bronze", "shaft"} else 0.79
    )
    shader.inputs["Metallic"].default_value = (
        0.29 if name in {"zinc", "bronze", "shaft"} else 0.02
    )
    return mat


def texture(mat: Material, axes: XYZ, strength: float, factor: float) -> None:
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    base = shader.inputs["Base Color"].default_value[:3]
    coords = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = axes
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 3.2
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    for index, scale in enumerate((1 - strength, 1 + strength)):
        ramp.color_ramp.elements[index].color = (*(c * scale for c in base), 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = factor
    bump.inputs["Distance"].default_value = 0.020
    tree.links.new(coords.outputs["Object"], mapping.inputs[0])
    tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])


def palette() -> dict[str, Material]:
    mats = {key: rough_material(key, color) for key, color in COLORS.items()}
    texture(mats["concrete"], (2.9, 2.9, 1.7), 0.20, 0.12)
    texture(mats["plywood"], (13, 0.58, 15), 0.31, 0.10)
    texture(mats["oak"], (0.68, 12, 13), 0.29, 0.13)
    texture(mats["wall"], (1.2, 2, 2), 0.12, 0.07)
    for key, color, level in (
        ("shaft", (0.56, 0.34, 0.11), 0.38),
        ("bronze", (0.42, 0.23, 0.07), 0.27),
    ):
        mat = mats[key]
        mat.cycles.emission_sampling = "NONE"
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = level
    mats["shaft_locator"] = g.material("Satin steel center buttons", (0.34, 0.40, 0.38))
    return mats


def axle_object(
    name: str,
    start: Vector,
    end: Vector,
    radius: float,
    material: Material,
    bevel: float = 0.0,
) -> Object:
    delta = end - start
    obj = cylinder(name, tuple((start + end) / 2), radius, delta.length, material)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    if bevel:
        mod = obj.modifiers.new("Machined rounded rim", "BEVEL")
        mod.width, mod.segments = bevel, 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def matte_direct(objects: list[Object]) -> None:
    for obj in objects:
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
        obj.visible_transmission = False
        obj.visible_volume_scatter = False


def axis_box(
    name: str, center: XYZ, dims: XYZ, angle: float, mat: Material, bevel: float = 0.0
) -> Object:
    obj = cube(name, center, dims, mat, bevel)
    obj.rotation_euler.z = angle
    return obj


def area_at(xyz: XYZ, aim: XYZ, size: float, watts: float) -> None:
    light = area(xyz, size, watts)
    light.rotation_euler = (
        (Vector(aim) - light.location).to_track_quat("-Z", "Y").to_euler()
    )


def build_floor(world: Record, mats: dict[str, Material]) -> None:
    cube("Concrete shop slab", (0, 0, -0.035), (7.8, 6.5, 0.07), mats["concrete"], 0)
    anchor_x, anchor_y = world["floor_anchor_offset"]
    pitch = world["floor_joint_pitch"]
    for k in range(-6, 7):
        x, y = anchor_x + pitch * k, anchor_y + pitch * k
        cube(
            f"North–south contraction joint {k}",
            (x, 0, 0.001),
            (0.009, 6.3, 0.002),
            mats["joints"],
            0,
        )
        cube(
            f"East–west contraction joint {k}",
            (0, y, 0.002),
            (7.6, 0.009, 0.002),
            mats["joints"],
            0,
        )

    for ix, iy, mat in world["floor_studs"]:
        xy = anchor_x + pitch * ix, anchor_y + pitch * iy
        cylinder("Recessed floor register", (*xy, 0.003), 0.026, 0.005, mats[mat])
        cylinder(
            "Floor register center", (*xy, 0.006), 0.006, 0.0018, mats["dark_steel"]
        )

    cube(
        "Green floor line",
        (0, world["strip_y"], 0.004),
        (5.56, 0.108, 0.002),
        mats["green"],
        0,
    )
    for x in (-3.42, 3.42):
        cube("Painted workshop wall", (x, 0, 1.55), (0.17, 6.4, 3.10), mats["wall"], 0)
        cube(
            "Scuffed skirting",
            (x * 0.974, 0, 0.084),
            (0.026, 6.35, 0.166),
            mats["skirting"],
            0,
        )
    for y in (-2.84, 2.75):
        cube("Painted workshop wall", (0, y, 1.59), (6.85, 0.15, 3.18), mats["wall"], 0)
        cube(
            "Scuffed skirting",
            (0, 0.97 * y, 0.081),
            (6.75, 0.026, 0.162),
            mats["skirting"],
            0,
        )


def build_bench(mats: dict[str, Material], clutter: bool) -> None:
    for middle, y in ((0.78, 2.20), (-2.04, -2.40)):
        cube(
            "Timber workbench top",
            (middle, y, 0.92),
            (2.30, 0.62, 0.083),
            mats["oak"],
            0.008,
        )
        for x in (middle - 1.02, middle + 1.02):
            for fy in (y - 0.25, y + 0.25):
                cube(
                    "Workbench leg",
                    (x, fy, 0.455),
                    (0.075, 0.075, 0.91),
                    mats["steel"],
                    0.003,
                )
        cube(
            "Lower tool shelf",
            (middle, y, 0.245),
            (2.04, 0.53, 0.049),
            mats["plywood"],
            0.006,
        )
        if not clutter:
            continue
        for x, dims in (
            (middle - 0.45, (0.38, 0.28, 0.20)),
            (middle + 0.58, (0.51, 0.27, 0.17)),
        ):
            cube(
                "Bench tool case",
                (x, y, 0.96 + dims[2] / 2),
                dims,
                mats["dark_steel"],
                0.015,
            )
        for x, off, radius in (
            (middle + 0.08, -0.21, 0.048),
            (middle + 0.21, -0.15, 0.041),
        ):
            cylinder(
                "Part-used tape roll",
                (x, y + off, 0.985),
                radius,
                0.043,
                mats["bronze"],
            )
        for k in range(4):
            cube(
                "Plywood cutoff stack",
                (middle - 0.54, y, 0.28 + 0.025 * k),
                (0.72, 0.30, 0.022),
                mats["plywood"],
                0.002,
            )
    for n in range(3):
        x = 2.88 + n * 0.095
        cube(
            "Leaning scenic strips",
            (x, 2.42, 0.73),
            (0.058, 0.044, 1.46),
            mats["plywood"],
            0.003,
        )


def build_deck(world: Record, mats: dict[str, Material]) -> dict[str, XYZ]:
    west, east, south, north = world["deck_bounds"]
    length, width = north - south, east - west
    z = world["deck_top"]
    cube(
        "Solid plywood staging deck",
        (0, 0, z - 0.034),
        (width - 0.03, length - 0.03, 0.065),
        mats["plywood"],
        0.006,
    )
    for x in (west + 0.035, east - 0.035):
        cube(
            "Welded longitudinal chassis rail",
            (x, 0, z - 0.071),
            (0.07, length, 0.135),
            mats["dark_steel"],
            0.004,
        )
        cube(
            "Galvanized rail cap",
            (x, 0, z - 0.004),
            (0.066, length, 0.012),
            mats["zinc"],
            0.002,
        )
    for y in (south + 0.035, north - 0.035):
        cube(
            "Welded end rail",
            (0, y, z - 0.071),
            (width - 0.137, 0.07, 0.135),
            mats["dark_steel"],
            0.004,
        )
    for x in (-0.68, 0.68):
        cube(
            "Wheel attachment rail",
            (x, 0, 0.395),
            (0.33, length - 0.11, 0.038),
            mats["dark_steel"],
            0.002,
        )

    for k in range(-4, 5):
        x = k * 0.219
        cube(
            "Deck board",
            (x, 0, z - 0.015),
            (0.216, length - 0.152, 0.032),
            mats["plywood"],
            0.0015,
        )
        for y in (-0.96, 0.0, 0.96):
            cylinder(
                "Countersunk fastener",
                (x, y, z + 0.0015),
                0.009,
                0.0032,
                mats["dark_steel"],
            )
    cube(
        "Riveted chassis spine",
        (0, 0, z + 0.004),
        (0.053, length - 0.048, 0.009),
        mats["steel"],
        0.002,
    )
    for y in SPINE_SCREWS:
        cylinder("Spine rivet", (0, y, z + 0.0115), 0.014, 0.005, mats["zinc"])

    for y in (-0.62, -1.07):
        cube(
            "Teal elastomer bumper",
            (west - 0.004, y, z - 0.060),
            (0.021, 0.102, 0.086),
            mats["bumper"],
            0.004,
        )
        cube(
            "Teal bumper top flange",
            (west + 0.027, y, z + 0.004),
            (0.067, 0.102, 0.011),
            mats["bumper"],
            0.002,
        )
        cylinder(
            "Bumper rivet", (west + 0.027, y, z + 0.011), 0.010, 0.004, mats["zinc"]
        )
    for x in (0.81, 0.97):
        cube(
            "Rust colored end stop",
            (x, north + 0.004, z - 0.060),
            (0.093, 0.020, 0.082),
            mats["rust_stop"],
            0.004,
        )
        cube(
            "Rust stop top flange",
            (x, north - 0.026, z + 0.004),
            (0.093, 0.067, 0.011),
            mats["rust_stop"],
            0.002,
        )
        cylinder(
            "Stop rivet", (x, north - 0.035, z + 0.011), 0.010, 0.004, mats["zinc"]
        )

    cube(
        "Under-deck tool tray",
        (0.015, 0.01, 0.248),
        (0.96, 1.16, 0.297),
        mats["dark_steel"],
        0.009,
    )
    cube(
        "Tray flanged base",
        (0.015, 0.01, 0.115),
        (0.976, 1.178, 0.035),
        mats["steel"],
        0.004,
    )
    cube(
        "Tray inspection plate",
        (0.50, 0.01, 0.261),
        (0.023, 1.077, 0.161),
        mats["steel"],
        0.004,
    )
    for y in (-0.47, 0.47):
        cube(
            "Tray latches",
            (0.517, y, 0.286),
            (0.018, 0.046, 0.067),
            mats["zinc"],
            0.003,
        )

    x, y = world["handle"]
    for dy in (-0.115, 0.115):
        cube(
            "Handle foot",
            (x, y + dy, z + 0.012),
            (0.087, 0.073, 0.023),
            mats["bronze"],
            0.004,
        )
        cylinder(
            "Brass handle riser", (x, y + dy, z + 0.077), 0.019, 0.116, mats["bronze"]
        )
    axle_object(
        "Brass handle grip",
        Vector((x, y - 0.116, z + 0.133)),
        Vector((x, y + 0.116, z + 0.133)),
        0.023,
        mats["shaft"],
        0.005,
    )
    return {
        "handle": (x, y, z + 0.133),
        **{f"spine_{i}": (0, y, z + 0.014) for i, y in enumerate(SPINE_SCREWS)},
    }


def build_wheel(
    item: Record, identifier: str, visible: bool, mats: dict[str, Material]
) -> Record:
    x, y = item["center"]
    theta = atan(item["slope"])
    axis = Vector((1, item["slope"], 0)).normalized()
    perpendicular = Vector((-axis.y, axis.x, 0))
    hub = Vector((x, y, WHEEL_RADIUS))
    if identifier == "teal":
        station = -1
    else:
        station = 1

    parts = [
        axis_box(
            f"{identifier} fixed flange",
            (x, y, 0.406),
            (0.432, 0.137, 0.040),
            theta,
            mats["zinc"],
            0.004,
        ),
        axle_object(
            f"{identifier} through axle",
            hub - axis * SHAFT_TIP,
            hub + axis * SHAFT_TIP,
            0.023,
            mats["shaft"],
            0.0015,
        ),
        axle_object(
            f"{identifier} tire",
            hub - axis * 0.064,
            hub + axis * 0.064,
            WHEEL_RADIUS - 0.001,
            mats["rubber"],
            0.005,
        ),
        axle_object(
            f"{identifier} center tread rib",
            hub - axis * 0.017,
            hub + axis * 0.017,
            WHEEL_RADIUS,
            mats["sidewall"],
        ),
    ]
    for sign in (-1, 1):
        fork = hub + sign * 0.174 * axis
        parts.append(
            axis_box(
                f"{identifier} rigid axle bearing arm",
                (fork.x, fork.y, 0.300),
                (0.035, 0.106, 0.199),
                theta,
                mats["steel"],
                0.003,
            )
        )
        parts.append(
            axle_object(
                "Bearing boss",
                hub + sign * axis * 0.163,
                hub + sign * axis * 0.202,
                0.038,
                mats["zinc"],
                0.002,
            )
        )
        parts.append(
            axle_object(
                "Pressed wheel rim",
                hub + sign * axis * 0.063,
                hub + sign * axis * 0.070,
                0.149,
                mats["zinc"],
                0.003,
            )
        )
        parts.append(
            axle_object(
                "Wheel hub",
                hub + sign * axis * 0.069,
                hub + sign * axis * 0.091,
                0.069,
                mats["steel"],
                0.003,
            )
        )
        parts.append(
            axle_object(
                "Shoulder nut",
                hub + sign * axis * 0.214,
                hub + sign * axis * 0.243,
                0.034,
                mats["bronze"],
                0.002,
            )
        )
        for offset in (-0.077, 0.077):
            bolt = fork + offset * perpendicular
            parts.append(
                cylinder(
                    "Fixed flange bolt head",
                    (bolt.x, bolt.y, 0.431),
                    0.017,
                    0.012,
                    mats["zinc"],
                )
            )
        parts.append(
            axle_object(
                "Axle end center",
                hub + sign * axis * (SHAFT_TIP - 0.001),
                hub + sign * axis * (SHAFT_TIP + 0.007),
                0.010,
                mats["shaft_locator"],
                0.002,
            )
        )

    if not visible:
        matte_direct(parts)
    ends = [tuple(hub + sign * axis * (SHAFT_TIP + 0.006)) for sign in (-1, 1)]
    return {
        "center": list(item["center"]),
        "slope": item["slope"],
        "axle_endpoints": ends,
        "contact": (x, y, 0),
        "tread_radius_m": WHEEL_RADIUS,
        "station": station,
    }


def build_balls(world: Record, mats: dict[str, Material]) -> None:
    for x, y in world["ball_supports"]:
        cube(
            "Ball support plate",
            (x, y, 0.391),
            (0.179, 0.169, 0.034),
            mats["dark_steel"],
            0.005,
        )
        cylinder("Ball support pillar", (x, y, 0.278), 0.047, 0.22, mats["steel"])
        cylinder("Ball support cup", (x, y, 0.144), 0.077, 0.09, mats["steel"])
        cylinder("Ball support lower ring", (x, y, 0.095), 0.071, 0.018, mats["zinc"])
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32, ring_count=16, radius=0.056, location=(x, y, 0.056)
        )
        ball = bpy.context.object
        ball.name = "Free rolling steel ball"
        ball.data.materials.append(mats["zinc"])
        for face in ball.data.polygons:
            face.use_smooth = True


def engraved(
    label: str, position: XYZ, size: float, angle: float, material: Material
) -> Object:
    curve = bpy.data.curves.new(f"Engraved {label}", "FONT")
    curve.body, curve.size = label, size
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    obj = bpy.data.objects.new(curve.name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler.z = angle
    curve.materials.append(material)
    return obj


def build_targets(
    world: Record, pairs: Record, role: int, mats: dict[str, Material]
) -> dict[str, XYZ]:
    z = world["deck_top"]
    evidence = {}
    for label, pair in pairs.items():
        x, y = pair["pin"]
        rotation = pi if label in "CD" else 0.0
        cylinder(f"Pin {label} base", (x, y, z + 0.009), 0.056, 0.018, mats["steel"])
        cylinder(f"Pin {label} head", (x, y, z + 0.028), 0.044, 0.028, mats[label])
        engraved(label, (x, y, z + 0.043), 0.057, rotation, mats["ink"])
        evidence[f"pin_{label}"] = (x, y, z + 0.043)

        x, y = pair["disc"]
        moving = [
            cylinder(
                f"Floor disc {label} base", (x, y, 0.009), 0.080, 0.018, mats["steel"]
            ),
            cylinder(
                f"Floor disc {label} face", (x, y, 0.018), 0.076, 0.014, mats[label]
            ),
            engraved(label, (x, y, 0.0254), 0.103, rotation, mats["ink"]),
        ]
        if role != (2 if label in "AB" else 4):
            matte_direct(moving)
        evidence[f"disc_{label}"] = (x, y, 0.0254)

    return evidence


def session(
    world: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    notes: dict[int, Record] = {}

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
        scene.render.dither_intensity = 0
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -0.25
        scene.render.image_settings.color_mode = "RGB"
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes["Background"]
        background.inputs["Color"].default_value = (0.79, 0.84, 0.96, 1)
        background.inputs["Strength"].default_value = 0.26

        mats = palette()
        area_at((-1.70, -1.28, 2.91), (0, 0, 0), 2.42, 670)
        area_at((1.96, 0.79, 2.75), (0, 0, 0), 2.05, 550)
        area_at((-2.20, -0.91, 0.83), (-0.5, -0.5, 0.21), 0.55, 29)
        area_at((2.02, 1.40, 0.85), (0.6, 0.8, 0.19), 0.59, 26)
        area_at((-0.26, -1.08, 0.19), (-0.80, -0.80, 0.17), 0.43, 10)
        area_at((0.13, 1.11, 0.19), (0.70, 1.00, 0.17), 0.42, 10)
        build_floor(world, mats)
        build_bench(mats, request.extra_clutter or preset.background_clutter)
        points = build_deck(world, mats)
        wheels = {}
        node = world["worlds"][state]
        for wheel, name, photo in zip(
            node["wheels"], ("teal", "rust"), (1, 3), strict=True
        ):
            wheels[name] = build_wheel(wheel, name, visible=role == photo, mats=mats)
            points.update(
                {f"{name}_{i}": p for i, p in enumerate(wheels[name]["axle_endpoints"])}
            )
            points[f"{name}_contact"] = wheels[name]["contact"]

        build_balls(world, mats)
        points.update(build_targets(world, node["pairs"], role, mats))
        x, y = world["floor_anchor_offset"]
        for i in range(-5, 6):
            for j in range(-5, 5):
                points[f"joint:{i}:{j}"] = (x + 0.6 * i, y + 0.6 * j, 0.003)
        points["strip_west"] = (-2.78, world["strip_y"], 0.005)
        points["strip_east"] = (2.78, world["strip_y"], 0.005)
        eye, aim, lens, scale, roll = CAMERAS[role]
        camera = g.perspective(eye, aim, lens)
        camera.name = capture.view.name
        if scale is not None:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = scale
            camera.rotation_euler = (0, 0, roll * pi / 180)
        camera.data.clip_start = 0.030

        notes[capture.view.id] = {
            "role": role,
            "state": state,
            "wheels": wheels,
            "pairs": node["pairs"],
            "ball_supports": world["ball_supports"],
            "reused_rigid_chassis": True,
            "witness_points": points,
        }
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        info = notes[capture.view.id]
        width, height = scene.render.resolution_x, scene.render.resolution_y
        projected = {}
        for key, point in info["witness_points"].items():
            p = world_to_camera_view(scene, camera, Vector(point))
            if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1:
                projected[key] = [round(width * p.x, 3), round(height * (1 - p.y), 3)]

        return info | {
            "camera_type": camera.data.type,
            "image_size": [width, height],
            "cpu_cycles": scene.cycles.device == "CPU",
            "projected_witnesses_for_renderer_audit": projected,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": world,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
