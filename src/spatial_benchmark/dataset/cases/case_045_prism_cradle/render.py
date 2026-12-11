"""CPU Cycles fixture and receiver rendering from the finite optical model."""

from math import cos, pi, radians, sin
from pathlib import Path
from typing import Any

import bpy
from bpy_extras.object_utils import world_to_camera_view
from bpy.types import Material, Object, Scene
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
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    BAFFLE_APERTURE_RADIUS,
    BAFFLE_HALF_THICKNESS,
    BAFFLE_Z,
    BENCH_Z,
    CRADLE_POSES,
    ENTRY_Z,
    FIDUCIALS,
    LENS_Z,
    PEG_PAIR,
    PHASE_ID,
    PLATE_BOUNDS,
    PORTS,
    REFERENCE,
    role_state,
)
from .optics import DIFFUSER_SIGMA, Point3, Wedge, make_wedges, ray_report

UNIT = 0.001
MATERIALS = {
    "bench": ((0.125, 0.129, 0.117), 0.22, 0.57),
    "bench_edge": ((0.037, 0.048, 0.046), 0.44, 0.51),
    "wall": ((0.24, 0.235, 0.204), 0.0, 0.70),
    "graphite": ((0.035, 0.044, 0.047), 0.46, 0.42),
    "black": ((0.012, 0.016, 0.018), 0.1, 0.64),
    "baffle": ((0.011, 0.011, 0.013), 0.0, 0.89),
    "steel": ((0.33, 0.36, 0.37), 0.74, 0.34),
    "steel_dark": ((0.11, 0.14, 0.16), 0.57, 0.46),
    "amber": ((0.39, 0.155, 0.040), 0.33, 0.38),
    "teal": ((0.036, 0.245, 0.245), 0.33, 0.38),
    "brass": ((0.63, 0.398, 0.104), 0.52, 0.36),
    "brass_cap": ((0.77, 0.48, 0.116), 0.48, 0.44),
    "red": ((0.61, 0.080, 0.024), 0.23, 0.43),
    "ivory": ((0.71, 0.75, 0.64), 0.04, 0.54),
    "screen_ink": ((0.067, 0.073, 0.063), 0.0, 0.72),
    "screen_grid": ((0.255, 0.269, 0.239), 0.0, 0.82),
    "stripe": ((0.98, 0.85, 0.38), 0.0, 0.43),
    "lens_ring": ((0.027, 0.032, 0.039), 0.18, 0.42),
    "lens": ((0.08, 0.21, 0.17), 0.18, 0.16),
    "rubber": ((0.07, 0.08, 0.077), 0.0, 0.80),
}
BASE_CAMERAS = {
    1: ((48, 0, 63), 16, 26, 0.424),
    2: ((48, 0, 400), -9, 4, 0.404),
    3: ((48, 0, 63), 165, 25, 0.421),
    4: ((48, 0, 400), 91, 4, 0.490),
    5: ((0, 0, 30), 0, 5, 0.680),
    6: ((0, 0, 30), -4, 5, 0.680),
    7: ((156, 0, 239), 0, 56, 0.115),
    8: ((0, 10, 30), 0, 0, 0.680),
}


def meters(point: Point3) -> Point3:
    return tuple(float(axis) * UNIT for axis in point)


def mat(name: str, color: Point3, metallic: float, roughness: float) -> Material:
    surface = bpy.data.materials.new(name)
    surface.use_nodes = True
    shader = surface.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return surface


def palette(index: float) -> dict[str, Material]:
    materials = {name: mat(name, *model) for name, model in MATERIALS.items()}
    glass = bpy.data.materials.new("Optical glass with polished plane faces")
    glass.use_nodes = True
    tree = glass.node_tree
    tree.nodes.clear()
    node = tree.nodes.new("ShaderNodeBsdfGlass")
    node.inputs["Color"].default_value = (0.949, 0.992, 0.982, 1)
    node.inputs["Roughness"].default_value = 0.019
    node.inputs["IOR"].default_value = index
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(node.outputs["BSDF"], out.inputs["Surface"])
    materials["glass"] = glass
    return materials


def box(
    name: str,
    point: Point3,
    size: Point3,
    material: Material,
    bevel: float = 0.0,
    spin: float = 0.0,
) -> Object:
    obj = cube(name, meters(point), meters(size), material, bevel * UNIT)
    obj.rotation_euler.z = radians(spin)
    return obj


def round_part(
    name: str, point: Point3, radius: float, height: float, material: Material
) -> Object:
    obj = cylinder(name, meters(point), radius * UNIT, height * UNIT, material)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def mesh_object(
    name: str, vertices: list[Point3], faces: list[tuple[int, ...]], material: Material
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([meters(point) for point in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    return obj


def ring(
    name: str,
    point: Point3,
    inner: float,
    outer: float,
    height: float,
    material: Material,
) -> Object:
    x, y, z = point
    sides = 48
    vertices = []
    for levels in (z - height / 2, z + height / 2):
        for radius in (outer, inner):
            vertices.extend(
                (
                    x + radius * cos(i * 2 * pi / sides),
                    y + radius * sin(i * 2 * pi / sides),
                    levels,
                )
                for i in range(sides)
            )
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.extend(
            [
                (i, j, 2 * sides + j, 2 * sides + i),
                (sides + j, sides + i, 3 * sides + i, 3 * sides + j),
                (2 * sides + i, 2 * sides + j, 3 * sides + j, 3 * sides + i),
                (j, i, sides + i, sides + j),
            ]
        )
    return mesh_object(name, vertices, faces, material)


def text_object(
    text: str, point: Point3, size: float, material: Material, spin: float = 0
) -> Object:
    data = bpy.data.curves.new(text, "FONT")
    data.body = text
    data.size = size * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(text, data)
    obj.location = meters(point)
    obj.rotation_euler.z = radians(spin)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    return obj


def perforated_panel(
    name: str,
    bounds: tuple[float, float, float, float],
    top: float,
    thickness: float,
    openings: list[tuple[float, float]],
    radius: float,
    material: Material,
) -> Object:
    x0, y0, x1, y1 = bounds
    panel = box(
        name,
        ((x0 + x1) / 2, (y0 + y1) / 2, top - thickness / 2),
        (x1 - x0, y1 - y0, thickness),
        material,
        min(0.9, thickness / 3),
    )
    for index, (x, y) in enumerate(openings):
        cutter = round_part(
            f"Temporary bore {index}", (x, y, top), radius, thickness * 3, material
        )
        mod = panel.modifiers.new("Finite circular through bore", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        bpy.context.view_layer.objects.active = panel
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    return panel


def key(
    materials: dict[str, Material],
    top: float,
    pose: tuple[float, float, float] = (0, 0, 0),
) -> dict[str, Point3]:
    marks = {}
    for name, position in FIDUCIALS.items():
        x, y = transform(position, pose)
        ring(
            f"{name} key seat",
            (x, y, top + 0.35),
            4.4,
            6.0,
            0.7,
            materials["steel_dark"],
        )
        round_part(f"{name} rounded key", (x, y, top + 0.9), 4.9, 1.8, materials[name])
        marks[name] = (x, y, top + 1.8)
    x, y = transform(PEG_PAIR, pose)
    round_part("Second brass key", (x, y, top + 0.9), 4.9, 1.8, materials["brass"])
    marks["brass_pair"] = (x, y, top + 1.8)
    return marks


def transform(
    point: tuple[float, float], pose: tuple[float, float, float]
) -> tuple[float, float]:
    x, y = point
    a, b, spin = pose
    angle = radians(spin)
    return (a + x * cos(angle) - y * sin(angle), b + x * sin(angle) + y * cos(angle))


def polygon_glass(name: str, wedge: Wedge, material: Material) -> Object:
    faces = [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    return mesh_object(name, list(wedge.corners()), faces, material)


def stripe(
    wedge: Wedge,
    near: float,
    far: float,
    a: float,
    b: float,
    paint: Material,
    lift: float = 0.10,
) -> Point3:
    points = [
        wedge.local(u, v, ENTRY_Z + wedge.height + u * wedge.slope + lift)
        for u, v in ((near, a), (far, a), (far, b), (near, b))
    ]
    mesh_object("Thick-edge paint on prism bevel", points, [(0, 1, 2, 3)], paint)
    mid, side = (near + far) / 2, (a + b) / 2
    return wedge.local(mid, side, ENTRY_Z + wedge.height + mid * wedge.slope + lift)


def instrument_module(
    layout: Record,
    node: Record,
    phase: str,
    materials: dict[str, Material],
    role: int,
) -> Record:
    setup = set(bpy.data.objects)
    wedges = make_wedges(layout, node, phase)
    centers = [value.center for value in wedges.values()]
    top = ENTRY_Z - 1.4
    panel = perforated_panel(
        f"{phase} replaceable indexed wedge carrier",
        PLATE_BOUNDS,
        top,
        12.2,
        centers,
        9.0,
        materials[phase],
    )
    marks = key(materials, top)
    edge_marks = {}
    glass_objects = {}
    for name, wedge in wedges.items():
        before = set(bpy.data.objects)
        x, y = wedge.center
        ring(
            "Circular prism restraint",
            (x, y, top + 0.70),
            13.2,
            37.0,
            1.37,
            materials["graphite"],
        )
        ring(
            "Engraved optical-axis sight ring",
            (x, y, top + 0.17),
            8.9,
            10.65,
            0.32,
            materials["ivory"],
        )
        obj = polygon_glass(f"Glass wedge {name}", wedge, materials["glass"])
        glass_objects[name] = [list(vertex.co / UNIT) for vertex in obj.data.vertices]
        stripe(wedge, 23.4, 25.6, -22.5, 22.5, materials["black"])
        marks_xyz = [
            stripe(wedge, 23.85, 25.25, b, b + 6.2, materials["stripe"], lift=0.15)
            for b in (-20.4, -9.2, 2.0, 13.2)
        ]
        edge_marks[name] = marks_xyz
        for side in (-1, 1):
            a, b, _ = wedge.local(side * 18.5, 28.4, top + 0.83)
            round_part(
                "Lens mount screw", (a, b, top + 0.89), 1.26, 1.1, materials["steel"]
            )
        if role == 7 and name in PORTS:
            omit_enclosed_meshes(before)
    text_object("REFERENCE", (149, -67, top + 0.11), 10.6, materials["ivory"])
    if role in (2, 4):
        omit_enclosed_meshes(setup)
    return {
        "mark_xyz": marks,
        "stripe_xyz": edge_marks,
        "stripe_plane_xyz": {
            name: [(p[0], p[1], top + 1.8) for p in edge]
            for name, edge in edge_marks.items()
        },
        "bank_plane_xy": {
            key: (*value.center, top + 0.18) for key, value in wedges.items()
        },
        "glass_vertices_mm": glass_objects,
        "carrier": panel.name,
    }


def omit_enclosed_meshes(before: set[Object]) -> None:
    """Cull only interiors behind the closed physical capture hood or divider."""
    for obj in set(bpy.data.objects) - before:
        obj.hide_render = True


def chassis(
    layout: Record,
    phase: str,
    optics: Record,
    materials: dict[str, Material],
    role: int,
) -> Record:
    centers = [tuple(layout["port_centers"][port]) for port in PORTS] + [
        tuple(layout["reference_input"])
    ]
    for index, (x, y) in enumerate(centers):
        round_part(
            f"Fixed collimator cylinder {index}",
            (x, y, 37),
            8.0,
            25.0,
            materials["lens_ring"],
        )
        round_part(
            f"Horizontal collimating exit lens {index}",
            (x, y, LENS_Z),
            6.3,
            1.2,
            materials["lens"],
        )
    shell = []
    shell.append(
        box(
            "Opaque light head base",
            (48.5, 0, 8.0),
            (321, 224, 22),
            materials["graphite"],
            1.4,
        ).name
    )
    for y in (-111, 111):
        shell.append(
            box(
                "Opaque side of emitter compartment",
                (48.5, y, 38),
                (321, 3.5, 55),
                materials["graphite"],
                0.45,
            ).name
        )
    for x in (-111.3, 208.2):
        shell.append(
            box(
                "Opaque end of emitter compartment",
                (x, 0, 38),
                (3.6, 220, 55),
                materials["graphite"],
                0.45,
            ).name
        )
    z = optics["receiver_z_mm"]
    for x, y in ((-107, -104), (-107, 104), (202, -103), (202, 103)):
        round_part(
            "Receiver tower post",
            (x, y, (z + ENTRY_Z) / 2 - 5),
            4.7,
            z - ENTRY_Z - 3,
            materials["steel"],
        )
    barrier = box(
        "Opaque divider isolating the reference bay",
        (95.5, 0, (z + ENTRY_Z) / 2),
        (3.0, 212.0, z - ENTRY_Z + 1),
        materials["baffle"],
        0.35,
    )
    baffles = []
    for bay, bounds, apertures in (
        (
            "main",
            (-109.0, -107.0, 94.3, 107.0),
            [optics["apertures"][p] for p in PORTS],
        ),
        ("reference", (97.0, -107.0, 205.0, 107.0), [optics["apertures"][REFERENCE]]),
    ):
        baffle = perforated_panel(
            f"Black {bay} ray aperture plate",
            bounds,
            BAFFLE_Z + BAFFLE_HALF_THICKNESS,
            BAFFLE_HALF_THICKNESS * 2,
            apertures,
            BAFFLE_APERTURE_RADIUS,
            materials["baffle"],
        )
        baffles.append(baffle.name)
        if role in (2, 4) or bay == "main":
            baffle.hide_render = True

    guards = []
    # The actual opaque inspection hood surrounds the whole optical sweep.
    # The reference bay is opened for the isolated macro; its divider stays.
    for name, x0, x1 in (("main", -109, 94), ("reference", 97, 206)):
        if name == "reference" and role == 7:
            continue
        for y in (-106.5, 106.5):
            guard = box(
                f"Solid {name} inspection hood side",
                ((x0 + x1) / 2, y, (z + ENTRY_Z) / 2 - 4),
                (x1 - x0, 2.6, z - ENTRY_Z),
                materials["graphite"],
                0.35,
            )
            guards.append(guard.name)
        x = -108.9 if name == "main" else 205.9
        guard = box(
            f"Solid {name} inspection hood end",
            (x, 0, (z + ENTRY_Z) / 2 - 4),
            (2.6, 212, z - ENTRY_Z),
            materials["graphite"],
            0.35,
        )
        guards.append(guard.name)
    return {
        "shell_objects": shell,
        "reference_divider": barrier.name,
        "aperture_plate": baffles,
        "opaque_hood_objects": guards,
        "shaft_axes": [(*point, LENS_Z) for point in centers],
        "phase_body": phase,
    }


def irradiance(
    name: str, point: Point3, strength: float, optical_sigma: float
) -> Material:
    """Apply the modeled finite opal response at the traced receiver point."""
    surface = bpy.data.materials.new(name)
    surface.use_nodes = True
    surface.cycles.emission_sampling = "NONE"
    tree = surface.node_tree
    tree.nodes.clear()
    world_pos = tree.nodes.new("ShaderNodeNewGeometry")
    dist = tree.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    tree.links.new(world_pos.outputs["Position"], dist.inputs[0])
    dist.inputs[1].default_value = meters(point)
    square = tree.nodes.new("ShaderNodeMath")
    square.operation = "MULTIPLY"
    tree.links.new(dist.outputs["Value"], square.inputs[0])
    tree.links.new(dist.outputs["Value"], square.inputs[1])
    exponent = tree.nodes.new("ShaderNodeMath")
    exponent.operation = "MULTIPLY"
    exponent.inputs[1].default_value = -0.5 / (optical_sigma * UNIT) ** 2
    tree.links.new(square.outputs[0], exponent.inputs[0])
    gaussian = tree.nodes.new("ShaderNodeMath")
    gaussian.operation = "EXPONENT"
    tree.links.new(exponent.outputs[0], gaussian.inputs[0])
    amount = tree.nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = strength
    tree.links.new(gaussian.outputs[0], amount.inputs[0])
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (1.0, 0.011, 0.004, 1.0)
    tree.links.new(amount.outputs[0], emission.inputs["Strength"])
    opal = tree.nodes.new("ShaderNodeBsdfDiffuse")
    opal.inputs["Color"].default_value = (0.24, 0.25, 0.225, 1.0)
    add = tree.nodes.new("ShaderNodeAddShader")
    tree.links.new(opal.outputs[0], add.inputs[0])
    tree.links.new(emission.outputs[0], add.inputs[1])
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(add.outputs[0], output.inputs["Surface"])
    return surface


def receiver(
    layout: Record,
    phase: str,
    node: Record,
    trace: Record,
    materials: dict[str, Material],
    role: int,
) -> Record:
    z = trace["receiver_z_mm"]
    # Open receiving windows let the traced beam reach the diffuser film.
    for x0, x1 in ((-110, -89.6), (91.7, 103.3), (201.7, 207)):
        box(
            "Vertical receiver window rail",
            ((x0 + x1) / 2, 0, z - 4),
            (x1 - x0, 177.18, 7.9),
            materials[phase],
            0.7,
        )
    for y in (-99.3, 99.3):
        box(
            "Horizontal receiver window rail",
            (48.5, y, z - 4),
            (317, 21.4, 7.9),
            materials[phase],
            0.7,
        )
    result = {"mark_xyz": key(materials, z), "bench_datums": {}}
    for name, bounds, active in (
        ("main", (-90, -89, 92, 89), node["active_port"]),
        ("reference", (103, -89, 202, 89), REFERENCE),
    ):
        hit = tuple(trace["ports"][active]["primary_hit_xyz_mm"])
        color = irradiance(f"Opal {name} receiver", hit, 2.4, DIFFUSER_SIGMA)
        x0, y0, x1, y1 = bounds
        pane = box(
            f"Frosted {name} diffuser card",
            ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.20),
            (x1 - x0, y1 - y0, 0.40),
            color,
            0.0,
        )
        if role == 7 and name == "main":
            pane.hide_render = True
        result[f"spot_{name}_xyz"] = hit
    for i in range(-80, 81, 20):
        box(
            "Card scored grid",
            (i, 0, z + 0.019),
            (0.23, 172, 0.025),
            materials["screen_grid"],
        )
        box(
            "Card scored grid",
            (1, i, z + 0.019),
            (176, 0.23, 0.025),
            materials["screen_grid"],
        )
    for name, (x, y) in layout["port_centers"].items():
        ring(
            "Print registration for undeflected optical axis",
            (x, y, z + 0.041),
            5.94,
            6.55,
            0.05,
            materials["screen_ink"],
        )
        result["bench_datums"][name] = (x, y, z + 0.07)
    rx, ry = layout["reference_input"]
    for scale in ((8.1, 0.50), (0.50, 8.1)):
        box(
            "Engraved reference cross",
            (rx, ry, z + 0.045),
            (*scale, 0.052),
            materials["screen_ink"],
        )
    result["bench_datums"]["reference_cross"] = (rx, ry, z + 0.08)
    text_object("REFERENCE", (153, -58, z + 0.085), 8.5, materials["screen_ink"])
    return result


def cradle(
    layout: Record, node: Record, letter: str, materials: dict[str, Material]
) -> Record:
    pose = CRADLE_POSES[letter]
    cx, cy, angle = pose
    top = 31.0
    box(
        "Indexed cradle deck " + letter,
        (cx, cy, top - 5.2),
        (220, 220, 10.4),
        materials["steel_dark"],
        1.5,
        angle,
    )
    box(
        "Raised service seating insert",
        (cx, cy, top + 0.55),
        (133, 133, 1.1),
        materials["steel"],
        1.5,
        angle,
    )
    marks = key(materials, top, pose)
    ports = {}
    for port, point in layout["port_centers"].items():
        x, y = transform(point, pose)
        ring(
            "Recessed collimator service datum collar",
            (x, y, top + 1.35),
            8.3,
            13.0,
            0.8,
            materials["steel_dark"],
        )
        round_part(
            "Dark service bore cap", (x, y, top + 1.23), 8.2, 0.2, materials["graphite"]
        )
        round_part("Bore axis pin", (x, y, top + 1.4), 4.2, 0.4, materials["black"])
        ports[port] = (x, y, top + 1.65)
    feet = []
    for i, point in enumerate(node["foot_triangles"][letter]):
        x, y = transform(point, pose)
        round_part(
            f"Cradle {letter} brass foot shaft {i}",
            (x, y, 12.1),
            8.5,
            37,
            materials["brass"],
        )
        ring(
            "Adjustment washer", (x, y, top + 0.75), 10.0, 14.5, 1.5, materials["steel"]
        )
        round_part(
            "Visible coaxial brass foot crown",
            (x, y, top + 2.7),
            11.0,
            5.4,
            materials["brass_cap"],
        )
        round_part(
            "Black stamped foot-center witness",
            (x, y, top + 5.46),
            1.5,
            0.16,
            materials["lens_ring"],
        )
        round_part("Rigid brass landing pad", (x, y, -5.4), 10.5, 3, materials["brass"])
        round_part(
            "Non-slip washer under brass contact",
            (x, y, -8.2),
            10.3,
            3.5,
            materials["rubber"],
        )
        feet.append((x, y, top + 5.55))
    x, y = transform((0, -99), pose)
    plaq = box(
        "Riveted cradle plaque",
        (x, y, top + 0.6),
        (34.5, 15.0, 1.2),
        materials["graphite"],
        0.75,
        angle,
    )
    text_object(letter, (x, y, top + 1.3), 11.8, materials["ivory"], angle)
    return {"mark_xyz": marks, "port_xyz": ports, "foot_xyz": feet, "plaque": plaq.name}


def clearance_plate(
    layout: Record, node: Record, materials: dict[str, Material]
) -> Record:
    witnesses = {}
    paint = mat("Bright vermilion machined fiducial", (0.95, 0.06, 0.013), 0, 0.66)
    surface = 34.0
    box(
        "Clearance gauge bench",
        (0, 8, 12),
        (626, 342, 25),
        materials["steel_dark"],
        2.0,
    )

    def mark(key: str, x: float, y: float, z: float = surface) -> None:
        round_part("Vermilion measuring fiducial", (x, y, z), 3.4, 0.7, paint)
        witnesses[key] = (x, y, z + 0.38)

    def label(name: str, x: float, y: float, size: float = 10.2) -> None:
        text_object(name, (x, y, surface), size, materials["ivory"])

    label("KEYED ADAPTOR CLEARANCE", 0, 163, 17.0)
    label("200 mm", -197, 127)
    box(
        "Ruled 200 mm reference bar", (-197, 113, 30.5), (200, 2, 2), materials["ivory"]
    )
    mark("scale_a", -297, 113)
    mark("scale_b", -97, 113)

    box(
        "Installed twin-detent slide",
        (0, 95, 27),
        (112, 50, 14),
        materials["steel"],
        2.5,
    )
    for stop in (-17, 17):
        round_part(
            "Available detent socket", (stop, 94, 34.1), 7.2, 0.2, materials["black"]
        )
    stop = node["clearance_detent"]
    round_part("Locked detent pin", (stop, 94, 37.0), 7.0, 6.2, materials["brass"])
    mark("chosen", stop, 94, 40.5)
    mark("slide_zero", 0, 117, 34.5)
    label("SEATED STOP", 0, 60)
    label("ADD STOP OFFSET TO EACH BORE", 0, 43, 8.7)
    label("+X >", 98, 117, 10.2)

    radius = layout["collar_radius_mm"]
    round_part(
        "Full circular collar gauge", (199, 92, 29.0), radius, 8.1, materials["steel"]
    )
    mark("collar_left", 199 - radius, 92)
    mark("collar_right", 199 + radius, 92)
    label("COLLIMATOR COLLAR", 199, 50)
    label("STOCK BORE AND KEY AXIS", 0, 20)

    for letter, x in zip("ABCD", (-228, -76, 76, 228), strict=True):
        shift = layout["bore_offsets_mm"][letter]
        bore = layout["bore_radii_mm"][letter]
        cx = x + shift
        ring(
            "Machined circular bore",
            (cx, -61, 28),
            bore,
            bore + 6,
            8,
            materials["steel"],
        )
        mark(f"{letter}_left", cx - bore, -61)
        mark(f"{letter}_right", cx + bore, -61)
        mark(f"{letter}_zero", x, -134)
        label(letter, x, -150, 16.4)
    return witnesses


def bench(materials: dict[str, Material], clutter: bool, paired: bool) -> None:
    box(
        "Steel optical workbench",
        (0, 38, BENCH_Z - 18),
        (1050, 746, 36),
        materials["bench"],
        5,
    )
    box(
        "Workbench raised back strip",
        (0, 389, 11),
        (1040, 15, 43),
        materials["bench_edge"],
        3,
    )
    box(
        "Workshop plaster sidewall",
        (0, 434, 210),
        (1610, 30, 505),
        materials["wall"],
        4,
    )
    if not clutter:
        return
    x = -317 if paired else -178
    steel = materials["steel"]
    box(
        "Stainless measuring scale parked at bench rear",
        (x, 190, 1),
        (101, 21, 3.2),
        steel,
        1.2,
        14,
    )
    for index in range(9):
        x0, y0 = transform((-40 + index * 10, 1), (x, 190, 14))
        box(
            "Scale etched interval",
            (x0, y0, 2.65),
            (0.5, 6.6, 0.06),
            materials["graphite"],
            0.0,
            14,
        )
    if paired:
        round_part(
            "Unused steel adjusting tool",
            (38, -157, 0.3),
            14,
            14,
            materials["graphite"],
        )
        box("Spanner handle", (87, -157, 0.3), (97, 12, 6.4), steel, 2)
    else:
        box(
            "Stack of lens wipes at bench rear",
            (240, 167, -2),
            (76, 53, 16),
            materials["ivory"],
            1.6,
            12,
        )


def lamp(p: Point3, aim: Point3, width: float, power: float) -> None:
    obj = area(meters(p), width * UNIT, power)
    obj.rotation_euler = (
        (Vector(meters(aim)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def camera_for(role: int, name: str) -> Object:
    aim, spin, tilt, scale = BASE_CAMERAS[role]
    camera = g.perspective(meters(aim), (0, 0, 0), 50)
    camera.name = name
    camera.rotation_euler = (radians(tilt), 0, radians(spin))
    camera.location = Vector(meters(aim)) + camera.rotation_euler.to_matrix() @ Vector(
        (0, 0, 1.0)
    )
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = scale
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.clip_start = 0.0005
    return camera


def project(scene: Scene, camera: Object, point: Point3) -> list[float]:
    p = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [
        round(scene.render.resolution_x * p.x, 4),
        round(scene.render.resolution_y * (1 - p.y), 4),
    ]


def map_points(data: Any, projection: Any) -> Any:
    if isinstance(data, dict):
        return {key: map_points(value, projection) for key, value in data.items()}
    if len(data) == 3 and all(isinstance(axis, (int, float)) for axis in data):
        return projection(tuple(data))
    return [map_points(value, projection) for value in data]


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    notes = {}
    optics = {
        world: {phase: ray_report(layout, value, phase) for phase in ("amber", "teal")}
        for world, value in layout["worlds"].items()
    }

    def prepare(capture: Capture) -> Scene:
        role, world = role_state(capture.variant, capture.view.id)
        node = layout["worlds"][world]
        scene = g.scene()
        width, height = (500, 1710) if role == 7 else (preset.width, preset.height)
        g.configure_render(
            scene, width, height, preset.threads, request.samples or preset.samples
        )
        for field in scene.render.bl_rna.properties:
            if field.identifier.startswith("use_stamp_"):
                setattr(scene.render, field.identifier, False)
        scene.render.image_settings.color_mode = "RGB"
        scene.view_settings.view_transform = "Standard"
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 5
        scene.cycles.diffuse_bounces = 0 if role in (2, 4, 7) else 1
        scene.cycles.transmission_bounces = 5
        scene.cycles.caustics_reflective = False
        scene.cycles.caustics_refractive = False
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[
            "Strength"
        ].default_value = 0.32
        scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (
            0.56,
            0.61,
            0.69,
            1,
        )
        mats = palette(layout["nominal_index"])
        bench(mats, request.extra_clutter or preset.background_clutter, role in (5, 6))
        lamp((-385, -310, 810), (0, 0, 85), 710, 5.8)
        lamp((380, 168, 650), (0, 0, 100), 510, 3.8)
        role_notes = {
            "role": role,
            "world": world,
            "render_engine": scene.render.engine,
            "render_device": scene.cycles.device,
        }
        if role in (1, 3):
            phase = PHASE_ID[role]
            box(
                "Inactive module service support",
                (48, 0, 21),
                (316, 219, 62),
                mats["graphite"],
                2.8,
            )
            role_notes["bank"] = instrument_module(layout, node, phase, mats, role)
        elif role in (2, 4, 7):
            phase = PHASE_ID[role]
            trace = optics[world][phase]
            role_notes["bank"] = instrument_module(layout, node, phase, mats, role)
            role_notes["chassis"] = chassis(layout, phase, trace, mats, role)
            role_notes["receiver"] = receiver(layout, phase, node, trace, mats, role)
        elif role in (5, 6):
            pairs = "AB" if role == 5 else "CD"
            role_notes["cradles"] = {
                letter: cradle(layout, node, letter, mats) for letter in pairs
            }
        else:
            role_notes["clearance"] = clearance_plate(layout, node, mats)
        camera_for(role, capture.view.name)
        notes[capture.variant, capture.view.id] = role_notes
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        info = notes[capture.variant, capture.view.id]

        def projection(point: Point3) -> list[float]:
            return project(scene, camera, point)

        info["size_px"] = [scene.render.resolution_x, scene.render.resolution_y]
        info["camera_type"] = camera.data.type
        info["camera_view_volume"] = {
            "type": "orthographic",
            "ortho_width_mm": camera.data.ortho_scale / UNIT,
            "projected_world_box": {
                "main_guard_begin": project(scene, camera, (92, 0, 120)),
                "main_guard_end": project(scene, camera, (92, 0, 405)),
            },
        }
        if "bank" in info:
            info["bank_pixel_witness"] = map_points(
                {
                    key: info["bank"][key]
                    for key in (
                        "mark_xyz",
                        "stripe_xyz",
                        "stripe_plane_xyz",
                        "bank_plane_xy",
                    )
                },
                projection,
            )
        if "receiver" in info:
            info["receiver_pixel_witness"] = map_points(info["receiver"], projection)
        if "cradles" in info:
            info["cradle_pixel_witness"] = map_points(
                {
                    name: {
                        key: value for key, value in fixture.items() if key != "plaque"
                    }
                    for name, fixture in info["cradles"].items()
                },
                projection,
            )
        if "clearance" in info:
            info["clearance_pixels"] = map_points(info["clearance"], projection)
        return info

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "finite_optics": optics,
            "light_transport_method": "Specular interface/baffle ray trace and isotropic opal receiver point spread function",
            "captures": [
                {
                    "variant": value.capture.variant,
                    "view": value.capture.view.id,
                    "path": value.capture.relative_path.as_posix(),
                    "sha256": value.sha256,
                    "findings": value.findings,
                }
                for value in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
