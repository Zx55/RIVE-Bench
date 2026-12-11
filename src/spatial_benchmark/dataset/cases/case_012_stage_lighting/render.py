"""Build the physical mirror, point-source cast shadow and catch stations."""

from __future__ import annotations

from itertools import product
from math import cos, pi, radians, sin, tan
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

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
from spatial_benchmark.dataset.cases.case_012_stage_lighting.layout import (
    Cart,
    answer,
    camera,
    carts,
    state,
)

Materials = dict[str, Material]


def box(
    name: str,
    lo: Point,
    hi: Point,
    material: Material,
    bevel: float = 0.0,
) -> Object:
    center = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    lengths = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, center, lengths, material, bevel)


def profile(
    name: str,
    points: list[Point],
    material: Material,
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def label(
    value: str,
    location: Point,
    height: float,
    material: Material,
    azimuth: float = 0,
    *,
    upright: bool = False,
) -> Object:
    font = bpy.data.curves.new(f"Painted {value}", "FONT")
    font.body = value
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = height
    obj = bpy.data.objects.new(f"Stencil {value}", font)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = (pi / 2, 0, pi / 2) if upright else (0, 0, azimuth)
    obj.location = location
    font.materials.append(material)
    obj.visible_shadow = False
    return obj


def paint(name: str, color: Point, roughness: float, dressed: bool) -> Material:
    material = g.material(name, color, shader="diffuse")
    if not dressed:
        return material

    tree = material.node_tree
    diffuse = next(node for node in tree.nodes if node.type == "BSDF_DIFFUSE")
    diffuse.inputs["Roughness"].default_value = roughness
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 78
    noise.inputs["Detail"].default_value = 2.0
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(0.82 * c for c in color), 1)
    ramp.color_ramp.elements[1].color = (*(1.13 * c for c in color), 1)
    tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], diffuse.inputs["Color"])
    return material


def floor_material(dressed: bool) -> Material:
    material = paint("Phenolic deck panels", (0.2, 0.16, 0.12), 0.68, dressed)
    tree = material.node_tree
    diffuse = next(node for node in tree.nodes if node.type == "BSDF_DIFFUSE")
    grid = tree.nodes.new("ShaderNodeTexBrick")
    coordinates = tree.nodes.new("ShaderNodeNewGeometry")
    grid.offset = 0
    grid.inputs["Scale"].default_value = 1
    grid.inputs["Brick Width"].default_value = 1
    grid.inputs["Row Height"].default_value = 1
    grid.inputs["Mortar Size"].default_value = 0.005
    grid.inputs["Color1"].default_value = (0.146, 0.126, 0.099, 1)
    grid.inputs["Color2"].default_value = (0.163, 0.145, 0.120, 1)
    grid.inputs["Mortar"].default_value = (0.065, 0.053, 0.042, 1)
    tree.links.new(coordinates.outputs["Position"], grid.inputs["Vector"])
    tree.links.new(grid.outputs["Color"], diffuse.inputs["Color"])
    if dressed:
        wear = tree.nodes.new("ShaderNodeTexNoise")
        wear.inputs["Scale"].default_value = 96
        wear.inputs["Detail"].default_value = 2
        tree.links.new(coordinates.outputs["Position"], wear.inputs["Vector"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.13
        bump.inputs["Distance"].default_value = 0.004
        tree.links.new(wear.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], diffuse.inputs["Normal"])
    return material


def place_stencil(
    position: tuple[float, float],
    value: int,
    materials: Materials,
    *,
    row: bool,
    west: bool = False,
) -> None:
    x, y = position
    ink = materials["amber tick" if row else "white tick"]
    if row:
        g.segment((x - 0.10, y), (x + 0.10, y), 0.006, 0.022, ink)
        loc = (x + 0.03, y - 0.125, 0.012) if west else (x - 0.23, y + 0.008, 0.012)
    else:
        g.segment((x, y - 0.10), (x, y + 0.10), 0.006, 0.022, ink)
        loc = (x + 0.135, y - 0.02, 0.012) if west else (x + 0.13, y - 0.109, 0.012)
    label(str(value), loc, 0.165, ink, -pi / 2 if west else 0)


def build_floor(materials: Materials, dressed: bool) -> None:
    box(
        "Square black stage floor panels",
        (-8.3, -6.3, -0.15),
        (13.3, 12.1, 0.00),
        floor_material(dressed),
    )
    for column in (7, 10):
        place_stencil((column, -0.77), column, materials, row=False)
    place_stencil((8.45, 0.0), 0, materials, row=True)
    for x, y, column in ((-4.0, -0.20, -4), (0.0, 3.47, 0)):
        place_stencil((x, y), column, materials, row=False)
    for y in (0, 1):
        place_stencil((-3.5, y), y, materials, row=True)
    for column in (-3, -2, -1, 0):
        place_stencil((column, -2.65), column, materials, row=False)
    place_stencil((0.56, -2.0), -2, materials, row=True)
    for row in range(4, 8):
        place_stencil((-5.65, row), row, materials, row=True, west=True)
    place_stencil((-5.0, 3.52), -5, materials, row=False, west=True)
    g.segment((-4.0, 0.0), (-0.8, 3.2), 0.006, 0.045, materials["amber tick"])


def build_hood(layout: Record, materials: Materials, dressed: bool) -> list[Object]:
    data = layout["hood"]
    x0, x1 = data["x_span"]
    a, b = data["opening_y"]
    c, d = data["opening_z"]
    y0, y1 = data["y_span"]
    z0, z1 = data["z_span"]
    faces = [
        box("Hood left cheek", (x0, y0, z0), (x1, a, z1), materials["black"]),
        box("Hood right cheek", (x0, b, z0), (x1, y1, z1), materials["black"]),
        box("Hood lintel", (x0, a, d), (x1, b, z1), materials["black"]),
        box("Hood sill", (x0, a, z0), (x1, b, c), materials["black"]),
    ]
    for f0, f1, g0, g1 in (
        (0.690, a, 1.16, 1.44),
        (b, 0.895, 1.16, 1.44),
        (a, b, 1.16, c),
        (a, b, d, 1.44),
    ):
        box(
            "Brass optical port bezel",
            (x0 - 0.004, f0, g0),
            (x0, f1, g1),
            materials["brass"],
        )
    eye = layout["cameras"][0]["location"]
    for angle in (43, 47):
        x = x0 - 0.005
        y = (x - eye[0]) * tan(radians(angle))
        z = layout["height"]
        box(
            "White angular calibration notch",
            (x - 0.001, y - 0.0014, z - 0.046),
            (x, y + 0.0014, z - 0.023),
            materials["white tick"],
        )
    for y in (0.03, 0.51):
        box(
            "Sight fixture anchor",
            (-4.17, y - 0.07, 0),
            (-4.03, y + 0.07, 0.09),
            materials["brass"],
            0.008 if dressed else 0.0,
        )
    return faces


def build_mirror(layout: Record, materials: Materials, dressed: bool) -> list[Object]:
    info = layout["mirror"]
    y0, y1 = info["y_span"]
    z0, z1 = info["z_span"]
    for seat in info["seats"]:
        box(
            "Fixed mirror locking shoe",
            (seat, y0 + seat - 0.085, 0),
            (seat + 0.14, y1 + seat + 0.09, 0.11),
            materials["steel"],
            0.004 if dressed else 0.0,
        )
        g.segment(
            (seat, y0 + seat - 0.33),
            (seat, y0 + seat - 0.12),
            0.005,
            0.022,
            materials["white tick"],
        )
        for y in (y0 + seat - 0.03, y1 + seat + 0.04):
            box(
                "Brass lock tab",
                (seat - 0.044, y - 0.021, 0.1105),
                (seat + 0.16, y + 0.021, 0.131),
                materials["brass"],
            )
    mirror = profile(
        "First-surface inspection mirror",
        [(0, y0, z0), (0, y1, z0), (0, y1, z1), (0, y0, z1)],
        materials["silver"],
    )
    backing = box(
        "Mirror opaque backing",
        (0.009, y0, z0 - 0.018),
        (0.090, y1, z1 + 0.02),
        materials["steel"],
        0.005 if dressed else 0.0,
    )
    cap = box(
        "Mirror upper trim",
        (-0.008, y0 - 0.003, z1),
        (0.104, y1 + 0.003, z1 + 0.032),
        materials["steel"],
        0.003 if dressed else 0.0,
    )
    upright = box(
        "Removable mirror upright",
        (0.03, y0, 0.103),
        (0.105, y0 + 0.047, z0),
        materials["steel"],
        0.003 if dressed else 0.0,
    )
    pieces = [mirror, backing, cap, upright]
    for piece in pieces:
        # The separate hard lamp is linked to the screen. Suppress secondary
        # diffuse appearance changes due to exchanging the alignment carriage.
        piece.visible_diffuse = False
    return pieces


def build_screen(layout: Record, materials: Materials, dressed: bool) -> Object:
    info = layout["receiver"]
    x = info["x"]
    y0, y1 = info["y_span"]
    z0, z1 = info["z_span"]
    screen = profile(
        "White photometric receiver",
        [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)],
        materials["receiver"],
    )
    box(
        "Receiver frame rear",
        (x - 0.105, y0, z0),
        (x - 0.009, y1, z1),
        materials["frame"],
        0.006 if dressed else 0.0,
    )
    for y in (y0 - 0.037, y1 + 0.037):
        box(
            "Receiver edge extrusion",
            (x - 0.075, y - 0.042, 0.0),
            (x + 0.009, y + 0.042, z1 + 0.05),
            materials["frame"],
            0.005 if dressed else 0.0,
        )
    for y in range(7, 10):
        for z in (0.18, 2.31):
            box(
                "Screen survey nib",
                (x + 0.0002, y - 0.009, z - 0.046),
                (x + 0.001, y + 0.009, z + 0.046),
                materials["survey"],
            )
        label(str(y), (x + 0.0013, y, 0.29), 0.144, materials["survey"], upright=True)
    return screen


def cast_lamp(
    layout: Record, receiver: Object, materials: Materials, dressed: bool
) -> tuple[Object, list[Object]]:
    h = layout["height"]
    for x in layout["lamp_seats"]:
        box(
            "Bolted followspot mounting pad",
            (x - 0.33, -0.54, 0),
            (x + 0.61, 0.52, 0.075),
            materials["steel"],
            0.009 if dressed else 0.0,
        )
        cylinder(
            "Brass lamp locator peg", (x, 0, 0.081), 0.063, 0.012, materials["brass"]
        )
        if dressed:
            for dx, dy in product((-0.26, 0.53), (-0.44, 0.44)):
                cylinder(
                    "Mounting bolt",
                    (x + dx, dy, 0.081),
                    0.019,
                    0.011,
                    materials["frame"],
                )

    upright = box(
        "Lamp stand",
        (0.21, -0.053, 0.07),
        (0.34, 0.053, h),
        materials["black"],
        0.007 if dressed else 0.0,
    )
    housing = box(
        "Black followspot body",
        (0.02, -0.18, h - 0.16),
        (0.54, 0.18, h + 0.18),
        materials["black"],
        0.010 if dressed else 0.0,
    )
    guard = box(
        "Followspot carry grip",
        (0.16, -0.248, h + 0.18),
        (0.46, 0.248, h + 0.235),
        materials["steel"],
        0.008 if dressed else 0.0,
    )
    lens = cylinder(
        "Front lens of followspot", (0, 0, h), 0.102, 0.010, materials["warm lens"]
    )
    lens.rotation_euler.y = pi / 2
    lens.visible_shadow = False
    rig = [upright, housing, guard, lens]

    emitter = bpy.data.lights.new("Small hard-source followspot", type="SPOT")
    emitter.color = (1.0, 0.88, 0.73)
    emitter.spot_size = radians(20)
    emitter.spot_blend = 0.0
    emitter.shadow_soft_size = 0.0015
    spot = bpy.data.objects.new("Hard source above locator peg", emitter)
    bpy.context.scene.collection.objects.link(spot)
    lit = bpy.data.collections.new("Screen illuminated by the hard followspot")
    lit.objects.link(receiver)
    spot.light_linking.receiver_collection = lit

    wash = area((-5.2, 8.0, 1.3), 3.8, 20)
    wash.name = "Broad close receiver wash"
    wash.rotation_euler.y = pi / 2
    wash.light_linking.receiver_collection = lit
    return spot, rig


def calibrate_spot(spot: Object, lamp: float, aim_y: float) -> None:
    """Approximate a fixture gobo and a small flat-field gain in angle space."""
    data = spot.data
    data.energy = 3000
    data.use_nodes = True
    tree = data.node_tree
    tree.nodes.clear()
    direction = tree.nodes.new("ShaderNodeNewGeometry")
    components = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(direction.outputs["Incoming"], components.inputs[0])

    def operation(name: str, a: object, b: object) -> object:
        node = tree.nodes.new("ShaderNodeMath")
        node.operation = name
        for index, value in enumerate((a, b)):
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            else:
                tree.links.new(value, node.inputs[index])
        return node.outputs[0]

    depth = lamp + 6.0
    raw_y = operation(
        "MULTIPLY",
        operation("DIVIDE", components.outputs["Y"], components.outputs["X"]),
        -depth,
    )
    raw_z = operation(
        "MULTIPLY",
        operation("DIVIDE", components.outputs["Z"], components.outputs["X"]),
        -depth,
    )
    target_y = operation("SUBTRACT", raw_y, aim_y)
    square_radius = operation(
        "ADD",
        operation("MULTIPLY", target_y, target_y),
        operation("MULTIPLY", raw_z, raw_z),
    )
    taper = tree.nodes.new("ShaderNodeMapRange")
    taper.clamp = True
    taper.interpolation_type = "SMOOTHSTEP"
    taper.inputs["From Min"].default_value = 0.210**2
    taper.inputs["From Max"].default_value = 0.250**2
    taper.inputs["To Min"].default_value = 1
    taper.inputs["To Max"].default_value = 0
    tree.links.new(square_radius, taper.inputs["Value"])

    distance_squared = operation(
        "ADD",
        depth**2,
        operation(
            "ADD",
            operation("MULTIPLY", raw_y, raw_y),
            operation("MULTIPLY", raw_z, raw_z),
        ),
    )
    compensation = operation(
        "MULTIPLY", operation("POWER", distance_squared, 1.5), 16.0 / (depth * 17.89**3)
    )
    gain = operation("MULTIPLY", taper.outputs["Result"], compensation)
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (1.0, 0.88, 0.73, 1.0)
    tree.links.new(gain, emission.inputs["Strength"])
    output = tree.nodes.new("ShaderNodeOutputLight")
    tree.links.new(emission.outputs[0], output.inputs["Surface"])


def deck_coords(cart: Cart, forward: float, lateral: float, z: float) -> Point:
    if cart.north:
        return cart.x + lateral, cart.y + forward, z
    return cart.x + forward, cart.y + lateral, z


def cart_station(cart: Cart, materials: Materials, dressed: bool) -> list[Object]:
    tone = tuple((channel / 255) ** 1.9 for channel in cart.color)
    surface = paint(f"{cart.label} enamel", tone, 0.57, dressed)
    bound = cart.half_width
    rail = 0.045 if dressed else 0.0
    pieces = []

    def member(
        name: str,
        ahead: float,
        lateral: float,
        z: float,
        length: float,
        width: float,
        height: float,
        material: Material,
        radius: float = 0.0,
    ) -> Object:
        size = (width, length, height) if cart.north else (length, width, height)
        obj = cube(
            name,
            deck_coords(cart, ahead, lateral, z),
            size,
            material,
            min(radius, 0.012),
        )
        pieces.append(obj)
        return obj

    for side in (-1, 1):
        edge = side * bound
        member(
            "Open tray inner rim",
            0,
            edge + side * 0.048,
            0.745,
            0.82,
            0.096,
            0.105,
            surface,
            rail,
        )
        member(
            "Cart chassis", 0, edge, 0.18, 0.74, 0.07, 0.068, materials["steel"], rail
        )
        for fwd in (-0.32, 0.32):
            member(
                "Cart leg",
                fwd,
                edge,
                0.44,
                0.062,
                0.062,
                0.55,
                materials["steel"],
                rail,
            )
            wheel = cylinder(
                "Rolling rubber wheel",
                deck_coords(cart, fwd, edge, 0.079),
                0.071,
                0.061,
                materials["rubber"],
            )
            wheel.rotation_euler = (0, pi / 2, 0) if cart.north else (pi / 2, 0, 0)
            pieces.append(wheel)
        a, b = (deck_coords(cart, f, edge, 0.005) for f in (0.72, 1.18))
        pieces.append(g.segment(a[:2], b[:2], 0.004, 0.023, materials["white tick"]))
    member("Tray rear flange", -0.455, 0, 0.745, 0.11, 2 * bound, 0.105, surface, rail)
    member("Tray front flange", 0.443, 0, 0.745, 0.086, 2 * bound, 0.105, surface, rail)
    plate = member(
        "Dark cart identity plate",
        -0.454,
        0,
        0.801,
        0.074,
        0.225,
        0.008,
        materials["frame"],
        0.006,
    )
    plate.visible_shadow = False
    badge = label(
        cart.label,
        deck_coords(cart, -0.455, 0, 0.808),
        0.094,
        materials["white tick"],
        0.0 if cart.north else -pi / 2,
    )
    pieces.append(badge)
    a, b = (deck_coords(cart, f, 0, 0.005) for f in (0.78, 1.52))
    pieces.append(g.segment(a[:2], b[:2], 0.004, 0.048, materials["amber tick"]))
    triangle = [
        deck_coords(cart, 1.64, 0.0, 0.009),
        deck_coords(cart, 1.44, -0.102, 0.009),
        deck_coords(cart, 1.44, 0.102, 0.009),
    ]
    pieces.append(
        profile("Painted forward arrow head", triangle, materials["amber tick"])
    )
    return pieces


def room_shell(materials: Materials, dressed: bool, clutter: bool) -> None:
    for name, lo, hi in (
        ("Rear workshop wall", (-8.4, 11.8, 0.0), (13.5, 12.0, 4.2)),
        ("Right workshop wall", (13.26, -6.3, 0.0), (13.45, 11.8, 4.2)),
        ("Near black backstage wall", (-8.4, -6.3, 0.0), (-8.25, 11.8, 4.2)),
    ):
        box(name, lo, hi, materials["wall"])
    box(
        "Black light trap curtain",
        (-7.2, 9.62, 0.0),
        (-3.8, 9.67, 3.0),
        materials["return curtain"],
    )
    if dressed:
        for x in (-7.61, -7.29, -6.97):
            box(
                "Blackout curtain folds",
                (x, 10.42, 0),
                (x + 0.12, 10.91, 3.8),
                materials["black"],
                0.055,
            )
    if clutter:
        for x, y in ((11.70, 2.21), (-3.47, -0.88), (-6.50, 4.0)):
            box(
                "Closed touring road case",
                (x - 0.31, y - 0.19, 0),
                (x + 0.31, y + 0.19, 0.47),
                materials["black"],
                0.024,
            )
            box(
                "Road case lid trim",
                (x - 0.324, y - 0.20, 0.44),
                (x + 0.325, y + 0.20, 0.45),
                materials["steel"],
                0.007,
            )
        for n in range(2):
            cable = bpy.data.curves.new("Coiled power lead", "CURVE")
            cable.dimensions = "3D"
            cable.bevel_depth = 0.012
            spline = cable.splines.new("POLY")
            spline.points.add(64)
            for i, point in enumerate(spline.points):
                theta = i * pi / 32
                r = 0.15 + 0.041 * n
                point.co = (9.40 + r * cos(theta), 0.76 + r * sin(theta), 0.024, 1)
            obj = bpy.data.objects.new("Coiled mains lead off beam", cable)
            bpy.context.scene.collection.objects.link(obj)
            cable.materials.append(materials["rubber"])


def world_position(
    scene: Scene, cam: Object, point: Point
) -> tuple[float, float, float]:
    u, v, depth = world_to_camera_view(scene, cam, Vector(point))
    return u * scene.render.resolution_x, (1 - v) * scene.render.resolution_y, depth


def first_hit(scene: Scene, start: Point, end: Point) -> str:
    a, b = Vector(start), Vector(end)
    delta = b - a
    dep = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, obj, _ = scene.ray_cast(
        dep, a, delta.normalized(), distance=delta.length + 0.00014
    )
    return obj.name if hit else ""


def inspect_capture(
    scene: Scene, cam: Object, world: Record, view: int, config: Record
) -> Record:
    target = (world["disk_x"], world["disk_y"], config["height"])
    mx = world["mirror"]
    h = config["height"]
    radius = world["radius"]
    lx = world["lamp"]
    sx = config["receiver"]["x"]
    eye = tuple(cam.location)
    virtual = (2 * mx - target[0], target[1], h)
    camera_fraction = (mx - eye[0]) / (virtual[0] - eye[0])
    shadow_fraction = (lx - sx) / (lx - target[0])
    shadow = (sx, target[1] * shadow_fraction, h)
    width, height = scene.render.resolution_x, scene.render.resolution_y

    target_box = tuple(
        (target[0], target[1] + dy, h + dz)
        for dy, dz in product((-radius, radius), repeat=2)
    )
    target_pixels = [world_position(scene, cam, point) for point in target_box]
    bounds = tuple(
        (min(values), max(values)) for values in zip(*target_pixels, strict=True)
    )
    excluded = (
        bounds[0][1] < 0
        or bounds[0][0] > width
        or bounds[1][1] < 0
        or bounds[1][0] > height
        or bounds[2][1] < 0
    )
    hood_hits = (
        [first_hit(scene, eye, point) for point in target_box] if view == 1 else []
    )
    if (
        view == 1
        and not excluded
        and not (len(set(hood_hits)) == 1 and hood_hits[0].startswith("Hood "))
    ):
        raise ValueError(f"Direct target envelope fails the hood check: {hood_hits}")
    if view != 1 and not excluded:
        raise ValueError(f"Direct target envelope intersects source {view}: {bounds}")

    optics = []
    for t in (0.0, pi / 2, pi, 3 * pi / 2, None):
        disk = (
            target
            if t is None
            else (
                target[0],
                target[1] + radius * 0.97 * cos(t),
                h + radius * 0.97 * sin(t),
            )
        )
        if view == 1:
            unfolded = (virtual[0], disk[1], disk[2])
            bounce = tuple(
                a + camera_fraction * (b - a)
                for a, b in zip(eye, unfolded, strict=True)
            )
            following = (bounce[0] - 0.0001, bounce[1], bounce[2])
            first = first_hit(scene, eye, bounce)
            second = (
                first_hit(scene, following, disk)
                if first.startswith("First-surface")
                else ""
            )
            optics.append((first, second))
        elif view == 2:
            lamp_to_disk = first_hit(scene, (lx - 0.006, 0, h), disk)
            point = (sx, disk[1] * shadow_fraction, h + (disk[2] - h) * shadow_fraction)
            disk_to_screen = first_hit(
                scene, (disk[0] - 0.0003, disk[1], disk[2]), point
            )
            optics.append((lamp_to_disk, disk_to_screen))

    if view == 1 and world["name"] != "omit-1":
        if not all(
            a.startswith("First-surface") and b.startswith("Hanging red")
            for a, b in optics
        ):
            raise ValueError(f"Reflection paths are obstructed: {optics}")
    if view == 2 and not all(
        a.startswith("Hanging red") and b.startswith("White photo") for a, b in optics
    ):
        raise ValueError(f"Physical cast-shadow paths are obstructed: {optics}")

    return {
        "view": view,
        "world": world["name"],
        "image_size": [width, height],
        "direct_disk_projected_bounds": bounds,
        "direct_disk_excluded_by_frustum": excluded,
        "direct_disk_corner_blockers": hood_hits,
        "ray_witnesses": optics,
        "reflected_center_px": world_position(scene, cam, virtual)[:2]
        if view == 1
        else None,
        "shadow_center_px": world_position(scene, cam, shadow)[:2]
        if view == 2
        else None,
    }


def stage_lighting(
    layout: Record,
    request: RenderRequest,
    preset: RenderPreset,
    *,
    omission: int | None = None,
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    dressed = request.stage != "prototype"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 1
    scene.cycles.use_denoising = dressed
    scene.cycles.denoising_use_gpu = False
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    colors = {
        "black": (0.061, 0.055, 0.047),
        "brass": (0.54, 0.36, 0.13),
        "steel": (0.27, 0.30, 0.30),
        "frame": (0.06, 0.07, 0.066),
        "receiver": (0.80, 0.78, 0.73),
        "survey": (0.23, 0.168, 0.096),
        "wall": (0.123, 0.105, 0.086),
        "rubber": (0.034, 0.032, 0.029),
    }
    mats = {key: paint(key, value, 0.68, dressed) for key, value in colors.items()}
    mats.update(
        {
            "silver": g.material(
                "Polished first surface silver", (0.95, 0.95, 0.95), shader="mirror"
            ),
            "warm lens": g.material("Visible followspot lens", (0.65, 0.40, 0.19)),
            "return curtain": g.material(
                "Nearly black matte optical return", (0.006, 0.006, 0.006)
            ),
            "white tick": g.material(
                "Pale high-contrast survey chalk", (0.68, 0.68, 0.60)
            ),
            "amber tick": g.material("Ochre survey chalk", (0.58, 0.36, 0.092)),
            "disk": g.material(
                "Evenly illuminated red test disk", (0.73, 0.046, 0.036)
            ),
        }
    )

    build_floor(mats, dressed)
    build_hood(layout, mats, dressed)
    moving_mirror = build_mirror(layout, mats, dressed)
    receiver = build_screen(layout, mats, dressed)
    spot, moving_lamp = cast_lamp(layout, receiver, mats, dressed)
    room_shell(mats, dressed, request.extra_clutter)
    fill_lights = []
    for x, y, strength in (
        (-4.3, -1.8, 230),
        (-4.5, 4.0, 260),
        (0.2, 2.5, 420),
        (8.4, -1.1, 460),
    ):
        soft = area((x, y, 4.05), 3.9, strength)
        soft.data.color = (0.94, 0.96, 1)
        fill_lights.append(soft)
    screen_stand = area((-4.8, 8.1, 3.7), 3.1, 80)
    screen_stand.rotation_euler = (
        (Vector((-6.0, 8.0, 1.1)) - screen_stand.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    fill_lights.append(screen_stand)

    starts = {
        key: {obj.name: obj.location.copy() for obj in sequence}
        for key, sequence in {"mirror": moving_mirror, "lamp": moving_lamp}.items()
    }
    target = profile(
        "Hanging red test disk",
        [(0, cos(j * 2 * pi / 128), sin(j * 2 * pi / 128)) for j in range(128)],
        mats["disk"],
    )
    target.visible_diffuse = False
    fine_clear = bpy.data.materials.new("Clear nylon suspension")
    fine_clear.use_nodes = True
    tree = fine_clear.node_tree
    glass = tree.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["Roughness"].default_value = 0.06
    tree.links.new(
        glass.outputs[0], tree.nodes.get("Material Output").inputs["Surface"]
    )
    wire = cylinder("Fine nylon suspension line", (0, 0, 0), 0.00015, 1, fine_clear)
    wire.visible_shadow = False
    wire.visible_diffuse = False
    cart_pieces: dict[str, list[Object]] = {}
    baseline = {cart.label: cart for cart in carts(state("base"))}
    for letter, cart in baseline.items():
        cart_pieces[letter] = cart_station(cart, mats, dressed)
    cart_origins = {
        obj.name: obj.location.copy() for parts in cart_pieces.values() for obj in parts
    }
    fill_receivers = bpy.data.collections.new("Room fill outside the test screen")
    fill_blockers = bpy.data.collections.new(
        "Room fill blockers outside the optical shuttle"
    )
    for obj in scene.objects:
        if obj.type not in {"MESH", "FONT", "CURVE"}:
            continue
        if obj != receiver:
            fill_receivers.objects.link(obj)
        if obj not in (target, wire, *moving_mirror, *moving_lamp):
            fill_blockers.objects.link(obj)
    for light in fill_lights:
        light.light_linking.receiver_collection = fill_receivers
        light.light_linking.blocker_collection = fill_blockers

    def prepare(capture: Capture) -> Scene:
        world = state(capture.variant, omission)
        view = capture.view.id
        for key, seq in (("mirror", moving_mirror), ("lamp", moving_lamp)):
            delta = Vector((world[key], world[key] if key == "mirror" else 0.0, 0.0))
            for obj in seq:
                obj.location = starts[key][obj.name] + delta

        h, lamp = layout["height"], world["lamp"]
        spot.location = (lamp, 0, h)
        aim_y = 8.0
        if world["name"] == "omit-2":
            aim_y = world["disk_y"] * (lamp + 6) / (lamp - world["disk_x"])
        receiver_center = Vector((layout["receiver"]["x"], aim_y, h))
        spot.rotation_euler = (
            (receiver_center - spot.location).to_track_quat("-Z", "Y").to_euler()
        )
        calibrate_spot(spot, lamp, aim_y)
        target.location = (world["disk_x"], world["disk_y"], h)
        target.scale = (1.0, world["radius"], world["radius"])
        base_z, roof = h + world["radius"] - 0.001, 3.9
        wire.location = (world["disk_x"] + 0.001, world["disk_y"], (base_z + roof) / 2)
        wire.scale.z = roof - base_z
        # These surveys are taken at different times in the same floor frame.
        # The optical photographs precede cart placement and the test light is
        # switched off before photographing the tracks and carts.
        optical = view < 5
        spot.hide_render = not optical
        for cart in carts(world):
            base = baseline[cart.label]
            delta = Vector((cart.x - base.x, cart.y - base.y, 0.0))
            for obj in cart_pieces[cart.label]:
                obj.hide_set(optical)
                obj.hide_render = optical
                if obj.type == "FONT":
                    obj.location = cart_origins[obj.name] + delta

        _, _, _, (width, height) = camera(view, preset.height)
        scene.render.resolution_x, scene.render.resolution_y = width, height
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        world = state(capture.variant, omission)
        view = capture.view.id
        _, _, lens, _ = camera(view, preset.height)
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.lens = lens
        if view == 4:
            cam.rotation_euler = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        return inspect_capture(scene, cam, world, view, layout)

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "primary": "base",
            "base": {"answer": answer(state("base"))},
            "twin": {"answer": answer(state("twin"))},
            "real_specular_bounce_and_physical_cast_shadow": True,
            "capture_controls": {
                str(i): {"answer": answer(state("base", i)), "state": state("base", i)}
                for i in range(1, 7)
            },
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "findings": item.findings,
                }
                for item in captures
            ],
            "extra_clutter": request.extra_clutter,
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
