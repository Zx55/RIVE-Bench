"""Assemble the sign, load tray and workshop, and audit evaluated source views."""

from fractions import Fraction
from math import atan2, cos, radians, sin
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.layout import (
    BASE_Z,
    CAPTURES,
    CORD_DEPTH,
    SHOTS,
    SIGN_FRONT,
    SIGN_MIDPOINT,
    SIZE,
    SOCKET_DATUM,
    answer,
    state,
)

Object = bpy.types.Object
Scene = bpy.types.Scene
Material = bpy.types.Material
XY = tuple[float, float]
Color = tuple[float, float, float]
FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
SIGN_INK = 0.02012
SIGN_FACE_OBJECTS = (
    "Opaque front enamel",
    "Warm apron inside keyline",
    "Blue inscription field",
    "Blue painted border",
    "Painted red diamond",
    "Upper printed word",
    "Lower printed word",
    "Thin painted separator",
    "Bronze pivot",
    "Deep pivot bearing",
)


def surface(
    name: str, color: Color, detail: bool, roughness: float, metal: float
) -> Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    if detail:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        texture = tree.nodes.new("ShaderNodeTexCoord")
        tree.links.new(texture.outputs["Object"], noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = 128
        noise.inputs["Detail"].default_value = 2.0
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.15
        bump.inputs["Distance"].default_value = 0.00085
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return material


def materials(dressed: bool) -> dict[str, Material]:
    values = {
        "wall": ((0.36, 0.421, 0.40), 0.95, 0, True),
        "floor": ((0.27, 0.235, 0.195), 0.78, 0, True),
        "gantry": ((0.038, 0.061, 0.059), 0.54, 0.32, False),
        "iron": ((0.14, 0.157, 0.15), 0.46, 0.52, False),
        "brass": ((0.51, 0.29, 0.092), 0.34, 0.50, False),
        "cream": ((0.80, 0.61, 0.325), 0.41, 0.08, False),
        "paper": ((0.92, 0.84, 0.65), 0.56, 0.0, False),
        "border": ((0.061, 0.145, 0.17), 0.44, 0.04, False),
        "panel": ((0.014, 0.062, 0.090), 0.43, 0.10, False),
        "cord": ((0.63, 0.011, 0.024), 0.77, 0, False),
        "red": ((0.43, 0.035, 0.027), 0.58, 0, False),
        "blue": ((0.025, 0.151, 0.33), 0.62, 0, False),
        "dark": ((0.016, 0.021, 0.016), 0.88, 0, False),
        "wood": ((0.41, 0.228, 0.10), 0.58, 0, True),
        "bench": ((0.21, 0.23, 0.188), 0.89, 0, True),
        "insert": ((0.18, 0.275, 0.207), 0.9, 0, True),
        "felt": ((0.32, 0.34, 0.235), 0.91, 0, True),
        "guide": ((0.32, 0.41, 0.30), 0.85, 0, False),
        "clutter": ((0.39, 0.282, 0.187), 0.86, 0, True),
    }
    return {
        key: surface(key, rgb, dressed and grain, rough, metal)
        for key, (rgb, rough, metal, grain) in values.items()
    }


def polygon(
    name: str,
    points: list[XY],
    bottom: float,
    top: float,
    material: Material,
) -> Object:
    count = len(points)
    vertices = [(x, y, z) for z in (bottom, top) for x, y in points]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces.extend(
        (i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count)
    )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def tube(name: str, p: Vector, q: Vector, radius: float, mat: Material) -> Object:
    delta = q - p
    obj = cylinder(name, tuple((p + q) / 2), radius, delta.length, mat)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def ring(
    name: str, center: Point, major: float, minor: float, material: Material
) -> Object:
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48,
        minor_segments=10,
        location=center,
        major_radius=major,
        minor_radius=minor,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    return obj


def ink(
    name: str, words: str, center: Point, size: float, material: Material
) -> Object:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = words
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    if FONT.is_file():
        curve.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    curve.size = size
    obj = bpy.data.objects.new(name, curve)
    obj.location = center
    bpy.context.collection.objects.link(obj)
    curve.materials.append(material)
    return obj


def sign_frame(data: Record, pivot: XY | None) -> Matrix:
    if pivot is None:
        sign_turn = data["position"]["direction"]
        origin_x, origin_y = data["position"]["origin"]
        origin = Vector(
            (origin_x / 1000, origin_y / 1000, BASE_Z + SIGN_FRONT + 0.0005)
        )
        return Matrix(
            (
                (sign_turn, 0, 0, origin.x),
                (0, sign_turn, 0, origin.y),
                (0, 0, 1, origin.z),
                (0, 0, 0, 1),
            )
        )

    cx, cy = map(Fraction, data["center"])
    angle = atan2(float(cx) / 1000 - pivot[0], pivot[1] - float(cy) / 1000)
    u = Vector((cos(angle), 0, -sin(angle)))
    v = Vector((sin(angle), 0, cos(angle)))
    origin = Vector(SIGN_MIDPOINT) - 0.7 * u - 0.5 * v

    return Matrix(
        (
            (u.x, v.x, 0, origin.x),
            (0, 0, -1, origin.y),
            (u.z, v.z, 0, origin.z),
            (0, 0, 0, 1),
        )
    )


def sign_body(
    layout: Record, data: Record, frame: Matrix, mats: dict[str, Material]
) -> tuple[list[Object], Object]:
    sign = layout["sign"]
    outline = [tuple(v / 1000 for v in xy) for xy in sign["vertices"]]
    shell = [
        polygon("Opaque front enamel", outline, 0.018, SIGN_FRONT, mats["cream"]),
        polygon("Opaque reverse enamel", outline, -SIGN_FRONT, -0.018, mats["cream"]),
    ]
    for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        start, end = Vector(a), Vector(b)
        side = end - start
        inward = Vector((-side.y, side.x)).normalized() * 0.002
        inner_a, inner_b = start + inward, end + inward
        shell.append(
            polygon(
                f"Opaque return {i + 1}",
                [a, b, tuple(inner_b), tuple(inner_a)],
                -0.019,
                0.019,
                mats["border"],
            )
        )
    border = [
        (0.032, 0.032),
        (1.368, 0.032),
        (1.368, 0.796),
        (1.196, 0.968),
        (0.032, 0.968),
    ]
    face = [
        polygon("Blue painted border", border, SIGN_FRONT, SIGN_INK, mats["border"]),
        polygon(
            "Warm apron inside keyline",
            [
                (0.039, 0.039),
                (1.361, 0.039),
                (1.361, 0.793),
                (1.193, 0.961),
                (0.039, 0.961),
            ],
            SIGN_INK,
            SIGN_INK + 0.00010,
            mats["cream"],
        ),
        polygon(
            "Blue inscription field",
            [(0.089, 0.156), (1.311, 0.156), (1.311, 0.738), (0.089, 0.738)],
            SIGN_INK + 0.0001,
            SIGN_INK + 0.0002,
            mats["panel"],
        ),
        ink(
            "Upper printed word",
            "MILL",
            (0.700, 0.559, SIGN_INK + 0.00031),
            0.267,
            mats["paper"],
        ),
        ink(
            "Lower printed word",
            "WORKS",
            (0.700, 0.324, SIGN_INK + 0.00031),
            0.227,
            mats["paper"],
        ),
        cube(
            "Thin painted separator",
            (0.7, 0.445, SIGN_INK + 0.00029),
            (0.64, 0.0028, 0.0001),
            mats["paper"],
            0,
        ),
    ]
    for x in (0.173, 0.214, 0.255):
        face.append(
            polygon(
                "Painted red diamond",
                [(x - 0.012, 0.87), (x, 0.845), (x + 0.012, 0.87), (x, 0.895)],
                SIGN_INK + 0.00010,
                SIGN_INK + 0.00021,
                mats["red"],
            )
        )
    for x_mm, y_mm in sign["pivots"]:
        x, y = x_mm / 1000, y_mm / 1000
        face.extend(
            (
                ring("Bronze pivot", (x, y, 0.021), 0.014, 0.0034, mats["brass"]),
                cylinder(
                    "Deep pivot bearing", (x, y, 0.0202), 0.012, 0.00045, mats["dark"]
                ),
            )
        )

    cx, cy = map(Fraction, data["center"])
    shell_x, shell_y = sign["shell_center"]
    ratio = Fraction(sign["shell_kg"], sign["ballast_kg"])
    mass_x = (cx + (cx - shell_x) * ratio) / 1000
    mass_y = (cy + (cy - shell_y) * ratio) / 1000
    width, length = (dim / 1000 for dim in sign["ballast_width_depth"])
    thickness = sign["ballast_kg"] / (sign["ballast_density_kg_m3"] * width * length)
    ballast = cube(
        "Concealed steel reinforcement",
        (float(mass_x), float(mass_y), 0.0),
        (width, length, thickness),
        mats["iron"],
        0,
    )
    bpy.context.view_layer.update()
    for obj in (*shell, *face, ballast):
        obj.matrix_world = frame @ obj.matrix_world

    return shell, ballast


def hang_rig(
    frame: Matrix, pivot: XY, mats: dict[str, Material]
) -> tuple[Object, list[Vector]]:
    cross_z = 2.549
    a = frame @ Vector((*pivot, 0))
    for x in (-1.108, 1.108):
        cube("Gantry upright", (x, 0.027, 1.27), (0.046, 0.067, 2.55), mats["gantry"])
        cube(
            "Gantry gusset",
            (x, 0.045, 2.49),
            (0.10, 0.071, 0.11),
            mats["gantry"],
            0.007,
        )
    cube(
        "Gantry crossbeam",
        (0, 0.028, cross_z),
        (2.28, 0.082, 0.051),
        mats["gantry"],
        0.008,
    )
    cube(
        "Hanging yoke carriage",
        (a.x, 0, 2.508),
        (0.083, 0.176, 0.039),
        mats["iron"],
        0.004,
    )
    for depth in (-0.071, 0.071):
        tube(
            "Balanced yoke arm",
            Vector((a.x, depth, a.z)),
            Vector((a.x, depth, 2.509)),
            0.0039,
            mats["iron"],
        )
    tube(
        "Freely rotating bearing pin",
        Vector((a.x, -0.074, a.z)),
        Vector((a.x, 0.074, a.z)),
        0.0065,
        mats["brass"],
    )
    b = Vector((a.x, -CORD_DEPTH, a.z))
    c = Vector((a.x, -CORD_DEPTH, 0.744))
    cord = tube("Red plumb cord", b, c, 0.0034, mats["cord"])
    ring("Plumb-cord eye", (a.x, -CORD_DEPTH - 0.002, a.z), 0.008, 0.0018, mats["cord"])
    bpy.ops.mesh.primitive_cone_add(
        vertices=48,
        radius1=0.001,
        radius2=0.014,
        depth=0.033,
        location=(c.x, c.y, c.z - 0.018),
    )
    bob = bpy.context.object
    bob.name = "Brass plumb bob"
    bob.data.materials.append(mats["brass"])
    tube("Brass bob collar", c, c - Vector((0, 0, 0.008)), 0.008, mats["brass"])

    return cord, [b, c]


def fixture(
    layout: Record, data: Record, mats: dict[str, Material]
) -> tuple[Object, dict[str, list[Vector]]]:
    tray = layout["tray"]
    for x in (0.025, 1.575):
        for y in (0.04, 1.155):
            cube("Bench leg", (x, y, 0.477), (0.09, 0.095, 0.954), mats["bench"], 0.009)
    cube("Bench top", (0.8, 0.6, 0.991), (1.76, 1.36, 0.101), mats["bench"], 0.014)
    cube(
        "Inert tray carrier",
        (0.8, 0.6, 1.035),
        (1.724, 1.324, 0.042),
        mats["wood"],
        0.008,
    )
    for x in (-0.031, 1.631):
        cube(
            "Oak tray rim, side",
            (x, 0.6, 1.055),
            (0.062, 1.324, 0.031),
            mats["wood"],
            0.003,
        )
    for y in (-0.031, 1.231):
        cube(
            "Oak tray rim, end",
            (0.8, y, 1.055),
            (1.60, 0.062, 0.031),
            mats["wood"],
            0.003,
        )
    for x in (0.042, 0.799, 1.555):
        for y in (-0.033, 1.233):
            cylinder(
                "Slotted brass rim fastener",
                (x, y, 1.0708),
                0.006,
                0.001,
                mats["brass"],
            )
            cube(
                "Fastener slot",
                (x, y, 1.0716),
                (0.0078, 0.001, 0.0006),
                mats["dark"],
                0,
            )
    polygon(
        "Red triangle tray datum",
        [(-0.051, 0.140), (-0.018, 0.174), (-0.051, 0.208)],
        1.0705,
        1.071,
        mats["red"],
    )
    for y in (0.151, 0.174, 0.197):
        cylinder("Blue dot tray datum", (1.644, y, 1.071), 0.009, 0.001, mats["blue"])

    # The fixed surround reaches the rim in both insert layouts. Only this
    # smaller sheet, wholly covered in the base dry fit, receives drill cuts.
    xmin, xmax = 0.250, 1.488
    ymin, ymax = 0.211, 0.989
    z = BASE_Z - 0.006
    for a, b, c, d in (
        (0, xmin, 0, 1.2),
        (xmax, 1.6, 0, 1.2),
        (xmin, xmax, 0, ymin),
        (xmin, xmax, ymax, 1.2),
    ):
        cube(
            "Permanent tray liner",
            ((a + b) / 2, (c + d) / 2, z),
            (b - a, d - c, 0.012),
            mats["insert"],
            0,
        )
    insert = cube(
        "Solid interchangeable rail-socket insert",
        ((xmin + xmax) / 2, (ymin + ymax) / 2, z),
        (xmax - xmin, ymax - ymin, 0.012),
        mats["insert"],
        0,
    )
    sockets: dict[str, list[Vector]] = {}
    for index, x_mm in enumerate(data["bases"], start=1):
        x = x_mm / 1000
        rows = [y / 1000 for y in tray["socket_rows"]]
        sockets[str(index)] = [Vector((x, y, BASE_Z + SOCKET_DATUM)) for y in rows]
        cube(
            "Fine fitted-rail scribe mark",
            (x, sum(rows) / 2, BASE_Z + 0.00008),
            (0.0018, rows[1] - rows[0] - 0.036, 0.00016),
            mats["guide"],
            0,
        )
        cylinder(
            "Rail number inlay",
            (x, 0.601, BASE_Z + 0.00014),
            0.022,
            0.00023,
            mats["paper"],
        )
        ink(
            f"Rail number {index}",
            str(index),
            (x, 0.601, BASE_Z + 0.00029),
            0.036,
            mats["dark"],
        )

        for y in rows:
            bore = cylinder(
                "Temporary drill tool", (x, y, BASE_Z), 0.0103, 0.009, mats["dark"]
            )
            bpy.context.view_layer.objects.active = insert
            cut = insert.modifiers.new("Blind drilled socket", "BOOLEAN")
            cut.object = bore
            cut.operation = "DIFFERENCE"
            bpy.ops.object.modifier_apply(modifier=cut.name)
            bpy.data.objects.remove(bore, do_unlink=True)
            ring(
                "Inset steel socket ferrule",
                (x, y, BASE_Z - 0.001),
                0.0093,
                0.0010,
                mats["iron"],
            )
            cylinder(
                "Dark recess interior",
                (x, y, BASE_Z - 0.0035),
                0.0088,
                0.0004,
                mats["dark"],
            )

    return insert, sockets


def aim_light(position: Point, size: float, watts: float, target: Point) -> None:
    light = area(position, size, watts)
    light.rotation_euler = (
        (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    )


def room(mats: dict[str, Material], hang: bool, dressed: bool, clutter: bool) -> None:
    cube("Concrete shop floor", (0.10, -0.50, -0.082), (8, 14, 0.16), mats["floor"], 0)
    cube("Painted workshop wall", (0, 1.94, 1.85), (9, 0.14, 3.7), mats["wall"], 0)
    cube("Workshop kickboard", (0, 1.854, 0.11), (8, 0.035, 0.22), mats["bench"], 0.004)
    if hang:
        aim_light((-2.4, -4.10, 4.6), 3.8, 690, (0, 0, 1.5))
        aim_light((2.8, -2.00, 3.1), 3.3, 330, (0, 0, 1.7))
        if dressed:
            for x in (-1.35, -0.65, 0.64, 1.36):
                cube(
                    "Back-wall sheet joint",
                    (x, 1.863, 1.87),
                    (0.003, 0.004, 3.20),
                    mats["bench"],
                    0,
                )
        if clutter:
            cube(
                "Rear cabinet, out of the rig",
                (-1.64, 1.46, 0.55),
                (0.75, 0.59, 1.10),
                mats["bench"],
                0.015,
            )
            for x in (-1.55, -1.40, -1.25):
                cylinder(
                    "Closed conservation canister",
                    (x, 1.38, 1.17),
                    0.05,
                    0.14,
                    mats["clutter"],
                )
                cylinder("Canister lid", (x, 1.38, 1.25), 0.052, 0.021, mats["iron"])
    else:
        aim_light((-0.75, -0.68, 4.8), 3.0, 400, (0.8, 0.6, 1.0))
        aim_light((2.05, 1.25, 4.40), 2.7, 310, (0.8, 0.6, 1.0))
        if clutter:
            cube(
                "Side workbench below tray plane",
                (1.4, 1.57, 0.83),
                (1.6, 0.29, 0.11),
                mats["wood"],
                0.01,
            )
            cube(
                "Stack of blotting papers",
                (1.56, 1.48, 0.915),
                (0.34, 0.20, 0.040),
                mats["paper"],
                0.003,
            )
            cube(
                "Folded conservation cloth",
                (0.24, -0.382, 0.82),
                (0.44, 0.28, 0.034),
                mats["felt"],
                0.013,
            )
            cube(
                "Supply table by the handling bench",
                (0.18, -0.44, 0.76),
                (1.07, 0.27, 0.093),
                mats["wood"],
                0.012,
            )


def point_px(scene: Scene, camera: Object, point: Vector) -> list[float]:
    xyz = world_to_camera_view(scene, camera, point)
    return [round(xyz.x * SIZE[0], 3), round((1 - xyz.y) * SIZE[1], 3)]


def covering_object(scene: Scene, camera: Object, point: Vector) -> str:
    eye = camera.matrix_world.translation
    ray = point - eye
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        eye,
        ray.normalized(),
        distance=ray.length + 0.003,
    )
    return obj.name if hit else ""


def skin_covers(skin: Object, camera: Object, point: Vector) -> bool:
    inverse = skin.matrix_world.inverted()
    start = inverse @ camera.matrix_world.translation
    delta = inverse @ point - start
    hit, _, _, _ = skin.ray_cast(start, delta.normalized(), distance=delta.length)
    return hit


def pixel_shift(first: list[float], second: list[float]) -> float:
    return round((Vector(first) - Vector(second)).length, 3)


def handling_tray(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    dressed = request.stage != "prototype"
    clutter = request.stage == "dressed" and request.extra_clutter
    marks: Record = {}

    def prepare(capture: Capture) -> Scene:
        intervention, original = CAPTURES[capture.view.id]
        data = state(capture.variant, intervention)
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.cycles.max_bounces = 5
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 2
        scene.world.color = (0.29, 0.305, 0.31)
        mats = materials(dressed)
        hang = original <= 2
        room(mats, hang, dressed, clutter)
        pivot = (
            tuple(value / 1000 for value in layout["sign"]["pivots"][original - 1])
            if hang
            else None
        )
        marks.clear()
        marks["data"] = data
        if original != 4:
            frame = sign_frame(data, pivot)
            shell, ballast = sign_body(layout, data, frame, mats)
            marks.update(frame=frame, shell=shell, ballast=ballast)
        if hang:
            _, marks["cord"] = hang_rig(frame, pivot, mats)
        else:
            _, marks["sockets"] = fixture(layout, data, mats)
            if original == 3:
                pad = polygon(
                    "Light-sealing protective interleaf",
                    [tuple(v / 1000 for v in xy) for xy in layout["sign"]["vertices"]],
                    -SIGN_FRONT - 0.0005,
                    -SIGN_FRONT,
                    mats["felt"],
                )
                pad.matrix_world = frame
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        if not hang:
            camera.rotation_euler = (0, 0, radians(SHOTS[original][4]))
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        intervention, original = CAPTURES[capture.view.id]
        findings = {"original": original, "state": intervention, "world": marks["data"]}
        if original != 4:
            frame, ballast = marks["frame"], marks["ballast"]
            front = [
                frame @ Vector((x / 1000, y / 1000, SIGN_FRONT))
                for x, y in layout["sign"]["vertices"]
            ]
            points = [
                ballast.matrix_world @ Vector((a, b, c))
                for a in (-0.49, 0.49)
                for b in (-0.49, 0.49)
                for c in (-0.49, 0.49)
            ]
            hides = [covering_object(scene, camera, point) for point in points]
            if not all(
                skin_covers(marks["shell"][0], camera, point) for point in points
            ):
                raise ValueError(
                    f"Sign enclosure fails the ballast camera contract: {hides}"
                )
            findings |= {
                "sign_front_vertices_px": [
                    point_px(scene, camera, point) for point in front
                ],
                "sign_front_world": [list(point) for point in front],
                "hidden_ballast_samples": hides,
                "ballast_samples_behind_enamel": len(points),
                "ballast_geometry": {
                    "center_world_m": list(ballast.matrix_world.translation),
                    "size_m": list(ballast.dimensions),
                },
            }

        if original <= 2:
            cord = marks["cord"]
            cord_px = [point_px(scene, camera, point) for point in cord]
            flattened = [Vector((p.x, -SIGN_FRONT, p.z)) for p in cord]
            worst = max(
                pixel_shift(observed, point_px(scene, camera, raw))
                for observed, raw in zip(cord_px, flattened, strict=True)
            )
            cord_at = [
                covering_object(scene, camera, cord[0].lerp(cord[1], t))
                for t in (0.11, 0.35, 0.66, 0.85)
            ]
            if set(cord_at) != {"Red plumb cord"}:
                raise ValueError(f"The visible plumb cord is occluded: {cord_at}")
            findings |= {
                "cord_px": cord_px,
                "max_cord_endpoint_plane_shift_px": worst,
                "max_cord_horizontal_plane_shift_px": max(
                    abs(observed[0] - point_px(scene, camera, raw)[0])
                    for observed, raw in zip(cord_px, flattened, strict=True)
                ),
                "cord_sample_objects": cord_at,
            }
        else:
            corners = [
                Vector((x, y, BASE_Z))
                for x, y in ((0, 0), (1.6, 0), (1.6, 1.2), (0, 1.2))
            ]
            datums = [
                Vector((x / 1000, y / 1000, 1.071))
                for x, y in layout["tray"]["fixture_marks"]
            ]
            findings |= {
                "tray_corners_px": [point_px(scene, camera, v) for v in corners],
                "signed_tray_datums_px": [point_px(scene, camera, v) for v in datums],
                "signed_tray_datum_colors": ["red triangle", "blue dots"],
                "socket_centers_px": {
                    number: [point_px(scene, camera, p) for p in pair]
                    for number, pair in marks["sockets"].items()
                },
            }
            fields = []
            for number, pair in marks["sockets"].items():
                for pos in (*pair, pair[0].lerp(pair[1], 0.5)):
                    for dx in (-0.022, 0, 0.022):
                        sample = pos + Vector((dx, 0, 0))
                        fields.append(covering_object(scene, camera, sample))
            if original == 3:
                if not all(hit.startswith(SIGN_FACE_OBJECTS) for hit in fields):
                    raise ValueError(
                        f"The dry-fit does not cover the socket field: {set(fields)}"
                    )
                findings["hidden_socket_field_rays"] = len(fields)
                findings["max_sign_to_tray_shift_px"] = max(
                    pixel_shift(
                        point_px(scene, camera, p),
                        point_px(scene, camera, Vector((p.x, p.y, BASE_Z))),
                    )
                    for p in front
                )
            else:
                findings["visible_socket_center_objects"] = [
                    covering_object(scene, camera, p - Vector((0, 0, 0.003)))
                    for pair in marks["sockets"].values()
                    for p in pair
                ]
                if not all(
                    hit.startswith("Dark recess interior")
                    for hit in findings["visible_socket_center_objects"]
                ):
                    raise ValueError(
                        f"A recessed socket center is hidden in the open tray: "
                        f"{findings['visible_socket_center_objects']}"
                    )
                findings["max_socket_datum_to_tray_shift_px"] = max(
                    pixel_shift(
                        point_px(scene, camera, p),
                        point_px(scene, camera, Vector((p.x, p.y, BASE_Z))),
                    )
                    for pair in marks["sockets"].values()
                    for p in pair
                )
        return findings

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "answers": {
                variant: answer(state(variant)) for variant in ("base", "twin")
            },
            "stage": request.stage,
            "extra_clutter": clutter,
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "camera": item.camera,
                    "findings": item.findings,
                    "sha256": item.sha256,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
