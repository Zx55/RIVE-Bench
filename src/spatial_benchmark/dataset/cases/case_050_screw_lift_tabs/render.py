"""Paved-yard CPU Cycles captures from the shared finite screw geometry."""

from collections.abc import Callable
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random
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
    ARM_OUTER_END,
    AXLE_RADIUS,
    BODY_THREADED_LENGTH,
    HEIGHT_RULE_MARKS,
    NOSE_THICKNESS,
    SUPPORT_RADIUS,
    WAX_DOT_LIMITS,
    role_state,
)
from .screw import Point3, point, radius_surface, surface_radius, wax_profile

Point2 = tuple[float, float]
WAX_CUT_PLANE = 0.713
MOUTH_BASE = 0.702
ANGLE_MARKS = (0, 90, 180, 270)
CAMERAS = {
    1: ((-0.009, -0.037, 0.717), 0.0, 6.0, 0.910),
    2: ((0.0, 0.0, 0.715), 4.0, -12.0, 0.715),
    3: ((0.0, 0.0, -0.036), 0.0, 10.0, 1.94),
    4: ((0.004, 0.0, 0.032), 90.0, 0.0, 0.965),
    5: ((0.004, 0.0, 0.052), 90.0, 0.0, 0.965),
}
COLORS = {
    "stone_a": ((0.29, 0.247, 0.168), 0.0, 0.88),
    "stone_b": ((0.24, 0.23, 0.211), 0.0, 0.83),
    "stone_c": ((0.36, 0.30, 0.232), 0.0, 0.89),
    "mortar": ((0.113, 0.121, 0.11), 0.0, 0.90),
    "wall": ((0.35, 0.325, 0.268), 0.0, 0.79),
    "wood": ((0.242, 0.158, 0.074), 0.0, 0.64),
    "green": ((0.105, 0.218, 0.186), 0.12, 0.48),
    "steel": ((0.36, 0.428, 0.408), 0.42, 0.51),
    "dark": ((0.052, 0.08, 0.072), 0.26, 0.54),
    "slot": ((0.046, 0.047, 0.039), 0.0, 0.91),
    "brass": ((0.68, 0.44, 0.13), 0.43, 0.44),
    "bronze": ((0.43, 0.29, 0.108), 0.49, 0.47),
    "yellow": ((0.64, 0.455, 0.22), 0.0, 0.59),
    "wax": ((0.49, 0.58, 0.278), 0.0, 0.61),
    "ivory": ((0.89, 0.88, 0.76), 0.0, 0.58),
    "jade": ((0.026, 0.312, 0.184), 0.10, 0.57),
    "ink": ((0.027, 0.029, 0.027), 0.0, 0.73),
    "A": ((0.49, 0.17, 0.10), 0.0, 0.52),
    "B": ((0.12, 0.296, 0.239), 0.0, 0.52),
    "C": ((0.139, 0.231, 0.402), 0.0, 0.52),
    "D": ((0.302, 0.136, 0.388), 0.0, 0.52),
}


def materials() -> dict[str, Material]:
    result = {}
    for name, (color, metal, roughness) in COLORS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        pbr = mat.node_tree.nodes["Principled BSDF"]
        pbr.inputs["Base Color"].default_value = (*color, 1)
        pbr.inputs["Roughness"].default_value = roughness
        pbr.inputs["Metallic"].default_value = metal
        if name in ("stone_a", "stone_b", "stone_c", "mortar", "wall", "wood", "wax"):
            tex = mat.node_tree.nodes.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = 27.0 if name != "wax" else 65.0
            chart = mat.node_tree.nodes.new("ShaderNodeTexCoord")
            mat.node_tree.links.new(chart.outputs["Object"], tex.inputs["Vector"])
            ramp = mat.node_tree.nodes.new("ShaderNodeValToRGB")
            for element, scale in zip(
                ramp.color_ramp.elements, (0.79, 1.13), strict=True
            ):
                element.color = (*(v * scale for v in color), 1.0)
            mat.node_tree.links.new(tex.outputs["Fac"], ramp.inputs[0])
            mat.node_tree.links.new(ramp.outputs[0], pbr.inputs["Base Color"])
        result[name] = mat
    return result


def box(
    name: str, at: Point3, extents: Point3, m: Material, bevel: float = 0
) -> Object:
    return cube(name, at, extents, m, bevel)


def disc(name: str, xyz: Point3, radius: float, thick: float, m: Material) -> Object:
    obj = cylinder(name, xyz, radius, thick, m)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def mesh(
    name: str,
    vertices: list[Point3],
    faces: list[tuple[int, ...]],
    palette: list[Material],
) -> Object:
    work = bpy.data.meshes.new(name)
    work.from_pydata(vertices, [], faces)
    work.update()
    item = bpy.data.objects.new(name, work)
    bpy.context.collection.objects.link(item)
    for mat in palette:
        work.materials.append(mat)
    return item


def section(
    name: str,
    axis: Point2,
    a: float,
    b: float,
    inside: float,
    outside: float,
    low: float,
    high: float,
    mat: Material,
) -> Object:
    count = max(5, round((b - a) / 3))
    angles = [a + (b - a) * i / count for i in range(count + 1)]
    x, y = axis
    verts = [
        (x + p[0], y + p[1], p[2])
        for z in (low, high)
        for r in (inside, outside)
        for p in (point(angle, r, z) for angle in angles)
    ]
    n = count + 1
    quads = []
    for i in range(count):
        j = i + 1
        quads.extend(
            [
                (i, 2 * n + i, 2 * n + j, j),
                (n + j, 3 * n + j, 3 * n + i, n + i),
                (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j),
                (j, n + j, n + i, i),
            ]
        )
    quads.extend(
        [(0, n, 3 * n, 2 * n), (2 * n + count, 3 * n + count, n + count, count)]
    )
    return mesh(name, verts, quads, [mat])


def ring(
    name: str, inside: float, outside: float, low: float, high: float, m: Material
) -> Object:
    return section(name, (0, 0), 0, 360, inside, outside, low, high, m)


def text(
    label: str,
    at: Point3,
    scale: float,
    mat: Material,
    upright: bool = False,
    spin: float = 0,
) -> None:
    data = bpy.data.curves.new(label, "FONT")
    data.body = label
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = scale
    obj = bpy.data.objects.new(label, data)
    obj.location = at
    obj.rotation_euler = (pi / 2 if upright else 0, 0, radians(spin))
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)


def pin(
    name: str, x: float, y: float, z: float, r: float, tone: str, m: dict[str, Material]
) -> Point3:
    disc(name + " washer", (x, y, z + 0.00095), r * 1.21, 0.0018, m["dark"])
    disc(name + " cap", (x, y, z + 0.0022), r, 0.0024, m[tone])
    return (x, y, z + 0.0035)


def ball(xyz: Point3, r: float, m: Material) -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=r, location=xyz
    )
    obj = bpy.context.object
    obj.name = "Brass spherical sweep roller"
    obj.data.materials.append(m)
    for poly in obj.data.polygons:
        poly.use_smooth = True


def yard(m: dict[str, Material], role: int, clutter: bool) -> None:
    z = -0.234
    seed = Random(23)
    box(
        "Paved service area grout", (0, 0, z - 0.024), (5, 5, 0.073), m["mortar"], 0.001
    )
    for row in range(-5, 6):
        for col in range(-5, 6):
            offset = 0.193 if row % 2 else 0
            box(
                "Frosted stone yard paver",
                (0.39 * col + offset, 0.30 * row, z + 0.006),
                (0.381, 0.291, 0.022),
                m[seed.choice(("stone_a", "stone_b", "stone_c"))],
                0.005,
            )
    if role in (4, 5):
        box(
            "Old low stone yard wall",
            (0, 0.673, 0.052),
            (4.0, 0.184, 0.668),
            m["wall"],
            0.009,
        )
        box("Wall coping", (0, 0.683, 0.382), (4.0, 0.224, 0.048), m["stone_a"], 0.009)
    if clutter and role in (1, 2):
        support = box(
            "A parked timber spacer off the service tray",
            (-0.405, 0.298, 0.684),
            (0.094, 0.042, 0.044),
            m["wood"],
            0.005,
        )
        support.rotation_euler.z = 0.30


def ruler_wax(m: dict[str, Material]) -> list[Point3]:
    a, b = WAX_DOT_LIMITS
    y, z = -0.153, WAX_CUT_PLANE - 0.002
    box(
        "Service half-metre rule",
        ((a + b) / 2, y, z - 0.008),
        (b - a + 0.022, 0.046, 0.016),
        m["yellow"],
        0.003,
    )
    for i in range(51):
        x = a + 0.01 * i
        extent = 0.017 if i % 5 == 0 else 0.007
        box(
            "Printed centimetre tick",
            (x, y - 0.020 + extent / 2, z + 0.001),
            (0.0015, extent, 0.0006),
            m["ink"],
        )
        if i % 10 == 0:
            text(str(i), (x, y + 0.009, z + 0.0016), 0.013, m["ink"])
    return [
        pin("Half-metre witness", x, y + 0.012, z, 0.0046, "ink", m) for x in (a, b)
    ]


def wax(node: Record, m: dict[str, Material]) -> Record:
    roof = WAX_CUT_PLANE
    box(
        "Timber impression stand",
        (0, 0.0, 0.638),
        (0.79, 0.414, 0.110),
        m["wood"],
        0.008,
    )
    box(
        "Galvanized impression straight jaws",
        (-0.012, 0.008, roof - 0.025),
        (0.632, 0.147, 0.027),
        m["green"],
        0.006,
    )
    box(
        "Dark backing behind the cut wax profile",
        (-0.014, 0.060, roof - 0.014),
        (0.572, 0.072, 0.014),
        m["dark"],
        0.003,
    )
    outline = wax_profile(node)
    low = -0.054
    verts = [(-0.29, low, roof), (0.269, low, roof)] + [
        (*p, roof) for p in reversed(outline)
    ]
    patch = mesh(
        "Cut surface of the real axial wax profile",
        verts,
        [tuple(range(len(verts)))],
        [m["wax"]],
    )
    solid = patch.modifiers.new("Actual thick wax specimen", "SOLIDIFY")
    solid.thickness = 0.018
    for x in (-0.314, 0.289):
        box(
            "Axial wax guide jaw",
            (x, 0.015, roof + 0.003),
            (0.025, 0.134, 0.018),
            m["steel"],
            0.003,
        )
    mark = pin("Jade key", -0.314, 0.075, roof + 0.012, 0.010, "jade", m)
    valleys = [
        (outline[i][0] + 0.004, 0.042, roof)
        for i in range(len(outline) - 1)
        if outline[i][1] < 0.050 and outline[i + 1][1] < 0.050
    ]
    return {
        "wax_edge_m": outline,
        "ruler_xyz": ruler_wax(m),
        "jade_xyz": mark,
        "wax_valleys_xyz": valleys,
        "pitch_m": node["thread_pitch_m"],
        "cut_plane": "constant azimuth axial generator",
    }


def lead_in(
    node: Record, axis_z: float, m: dict[str, Material]
) -> tuple[Object, list[Point3]]:
    n = 240
    profile = [surface_radius(i * 360 / n, 0, node) for i in range(n)]
    # A square driver socket is a real hole through the machined upper face.
    inner = []
    for i in range(n):
        theta = radians(i * 360 / n)
        inner.append(0.044 / max(abs(cos(theta)), abs(sin(theta))))
    verts = [
        point(i * 360 / n, r, axis_z + z)
        for z in (-NOSE_THICKNESS, 0)
        for values in (profile, inner)
        for i, r in enumerate(values)
    ]
    quads = []
    for i in range(n):
        j = (i + 1) % n
        quads.extend(
            [
                (i, j, j + 2 * n, i + 2 * n),
                (i + n, i + 3 * n, j + 3 * n, j + n),
                (i + 2 * n, j + 2 * n, j + 3 * n, i + 3 * n),
                (i + n, j + n, j, i),
            ]
        )
    item = mesh(
        "Physical removable axial lead-in nose with open groove cutouts",
        verts,
        quads,
        [m["brass"], m["bronze"]],
    )
    for face in item.data.polygons:
        if face.index % 4 in (0, 1):
            face.material_index = 1
    mouths = [
        point(a, 0.130, axis_z - NOSE_THICKNESS + 0.002)
        for a in node["end_starts_azimuths_deg"]
    ]
    return item, mouths


def head(node: Record, m: dict[str, Material]) -> Record:
    z = MOUTH_BASE
    box(
        "Timber stage beneath the lifted nose plate",
        (0.012, 0.0, z - 0.09),
        (0.56, 0.44, 0.087),
        m["wood"],
        0.012,
    )
    disc(
        "The cast steel mouth gauge's base", (0, 0, z - 0.059), 0.238, 0.067, m["green"]
    )
    ring("Outer gauge sleeve", 0.162, 0.233, z - 0.029, z + 0.004, m["steel"])
    ring(
        "Opaque support seat behind the actual cut groove openings",
        0.053,
        0.167,
        z - NOSE_THICKNESS - 0.003,
        z - NOSE_THICKNESS - 0.001,
        m["slot"],
    )
    disc(
        "Floor of the real square drive socket",
        (0, 0, z - NOSE_THICKNESS - 0.001),
        0.074,
        0.001,
        m["slot"],
    )
    obj, mouths = lead_in(node, z, m)
    marks = [point(a, 0.137, z + 0.0001) for a in ANGLE_MARKS]
    bore_ring = [point(a, 0.131, z) for a in range(360)]
    floor_ring = [point(a, 0.131, z - NOSE_THICKNESS - 0.001) for a in range(360)]
    jade = pin("Jade locating screw", -0.164, 0.129, z + 0.004, 0.011, "jade", m)
    return {
        "mouth_xyz": mouths,
        "outer_end_profile_m": [list(v.co) for v in obj.data.vertices],
        "shaft_radius_m": node["shaft_outer_radius"],
        "hand_neutral_entry": True,
        "exposed_depth_m": NOSE_THICKNESS,
        "frame_xyz": marks,
        "bore_ring_xyz": bore_ring,
        "floor_ring_xyz": floor_ring,
        "jade_xyz": jade,
    }


def line_solid(name: str, p: Point3, q: Point3, radius: float, mat: Material) -> None:
    a, b = Vector(p), Vector(q)
    axis = b - a
    shape = disc(name, tuple((a + b) / 2), radius, axis.length, mat)
    shape.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()


def arrow_mark(parked: float, sense: int, m: dict[str, Material]) -> list[Point3]:
    radius, surface = 0.302, -0.047
    tail, seam, tip = (parked + sense * offset for offset in (11, 45, 57))
    count = 20
    angles = [tail + (seam - tail) * i / count for i in range(count + 1)]
    vertices = [
        point(angle, radius + width, surface)
        for angle in angles
        for width in (-0.010, 0.010)
    ]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(count)]
    end = len(vertices)
    vertices.extend(
        [
            point(seam, radius - 0.032, surface),
            point(seam, radius + 0.032, surface),
            point(tip, radius, surface),
        ]
    )
    faces.append((end, end + 1, end + 2))
    mesh(
        "Continuous contrasting paint on the stationary cover",
        vertices,
        faces,
        [m["ink"]],
    )
    return [point(angle, radius, surface) for angle in (tail + sense, tip - sense * 2)]


def stop(
    label: str,
    state: Record,
    pivot: Point2,
    angle: float,
    m: dict[str, Material],
    side: bool,
) -> Record:
    spec = state["tabs"][label]
    drift = spec["halfspan_deg"]
    inside, outside = spec["radius"]
    low, high = spec["height"]
    stem = section(
        "Outer support foot of carriage " + label,
        pivot,
        angle - drift - 1.4,
        angle + drift + 1.4,
        SUPPORT_RADIUS,
        0.602,
        -0.079,
        -0.065,
        m["dark"],
    )
    section(
        "Radially outboard inspection cartridge " + label,
        pivot,
        angle - drift * 0.56,
        angle + drift * 0.56,
        SUPPORT_RADIUS,
        0.591,
        -0.066,
        high - 0.005,
        m["steel"],
    )
    object_ = section(
        "Finite thickness tab " + label,
        pivot,
        angle - drift,
        angle + drift,
        inside,
        outside,
        low,
        high,
        m[label],
    )
    section(
        "Bridge from stop tab to external support " + label,
        pivot,
        angle - drift,
        angle + drift,
        outside - 0.001,
        SUPPORT_RADIUS + 0.003,
        low,
        high,
        m[label],
    )
    x, y = pivot
    if side:
        z = -0.042
        box(
            "Vertical inspection plate " + label,
            (x, 0.022, z),
            (0.063, 0.006, 0.021),
            m["dark"],
            0.001,
        )
        text(label, (x, 0.0188, z), 0.018, m["ivory"], upright=True)
    else:
        px, py, _ = point(angle, 0.626, 0)
        plaque = box(
            "Fixed labeled seat on the outer guide " + label,
            (x + px, y + py, -0.023),
            (0.064, 0.046, 0.006),
            m["ivory"],
            0.002,
        )
        plaque.rotation_euler.z = radians(angle + 90)
        text(label, (x + px, y + py, -0.0195), 0.028, m["ink"], spin=10)
    witness_top = point(angle, 0.519, high)
    witness_low = point(angle, 0.519, low)
    return {
        "inside": inside,
        "outside": outside,
        "bounds_height": [low, high],
        "center_angle_deg": angle,
        "foot_min_radius": SUPPORT_RADIUS,
        "span_deg": drift,
        "part_name": object_.name,
        "foot_name": stem.name,
        "edges_xyz": [
            [x + witness_low[0], y + witness_low[1], witness_low[2]],
            [x + witness_top[0], y + witness_top[1], witness_top[2]],
        ],
        "sector_xyz": [
            point(angle - drift, inside, high),
            point(angle + drift, inside, high),
            point(angle, inside, high),
            point(angle, outside, high),
            point(angle, 0.566, high),
        ],
    }


def overhead(node: Record, m: dict[str, Material]) -> Record:
    box(
        "Low anchored oak and iron exhibit",
        (0, 0, -0.159),
        (1.42, 1.43, 0.15),
        m["wood"],
        0.017,
    )
    disc("Main fixed steel collar", (0, 0, -0.100), 0.686, 0.105, m["green"])
    ring("Bright rim", (0.644), 0.681, -0.050, -0.043, m["steel"])
    ring("Outer recessed seat track", 0.583, 0.638, -0.051, -0.042, m["dark"])
    ring("Raised peripheral cage edge", 0.611, 0.632, -0.042, -0.028, m["green"])
    disc(
        "Closed guide cover physically hides the screw's helical continuation",
        (0, 0, -0.056),
        0.480,
        0.013,
        m["green"],
    )
    ring("Exposed circular cover seam", 0.468, 0.486, -0.050, -0.046, m["steel"])
    disc("Top of the drive cap", (0, 0, -0.020), 0.157, 0.052, m["steel"])
    disc("Central rigid handle cap", (0, 0, 0.010), 0.102, 0.026, m["dark"])
    verts, faces = radius_surface(node, 0, -BODY_THREADED_LENGTH)
    working = mesh(
        "Full helical screw inside the sealed guide", verts, faces, [m["bronze"]]
    )
    working.location.z = -0.064
    # The complete shaft is below the opaque steel collar and the paving.
    # Exclude its concealed faces from illumination as well as camera rays.
    working.hide_render = True
    marks = {}
    for a in range(0, 360, 10):
        value = 0.640 if a % 30 == 0 else 0.647
        section(
            "Visible collar graduation",
            (0, 0),
            a - 0.25,
            a + 0.25,
            value,
            0.662,
            -0.0425,
            -0.041,
            m["ivory"],
        )
    for a in ANGLE_MARKS:
        px, py, _ = point(a, 0.667, 0)
        marks[str(a)] = pin("Fixed cardinal lug", px, py, -0.042, 0.010, "ivory", m)
    for a in (45, 140, 223, 306):
        px, py, _ = point(a, 0.625, 0)
        pin("Fixed outer-collar bolt", px, py, -0.027, 0.014, "steel", m)
    jade = pin("Fixed jade key", -0.115, 0, 0.007, 0.013, "jade", m)
    angle = node["parked_arm_bearing_deg"]
    pointer = arrow_mark(angle, node["rising_turn_sign"], m)
    end = point(angle, ARM_OUTER_END, 0)
    head = point(angle, node["roller_swing_radius_m"], 0)
    tp = point(angle, (0.094 + ARM_OUTER_END) / 2, 0)
    grip = box(
        "Flat-end rigid handle encloses its own thinner drive axle",
        tp,
        (ARM_OUTER_END - 0.094, 0.059, 0.027),
        m["dark"],
        0.005,
    )
    grip.rotation_euler.z = radians(angle)
    line_solid(
        "Only the slim axle continues beyond the main handle",
        end,
        head,
        AXLE_RADIUS,
        m["steel"],
    )
    ball(head, node["roller_radius_m"], m["brass"])
    parts = {
        label: stop(
            label, node, (0.0, 0.0), angle - rule["clockwise_center_deg"], m, side=False
        )
        for label, rule in node["tabs"].items()
    }
    return {
        "tabs": parts,
        "roller_xyz": head,
        "hub_xyz": (0, 0, 0.024),
        "direction_xyz": pointer,
        "arrow_ring_xyz": [point(a, 0.302, -0.047) for a in range(360)],
        "sector_ring_xyz": [point(a, 0.519, 0) for a in range(360)],
        "axis_sign": node["rising_turn_sign"],
        "circle_marks_xyz": marks,
        "jade_xyz": jade,
        "arm_outer_end": ARM_OUTER_END,
        "roller_radius": node["roller_radius_m"],
        "axle_radius": AXLE_RADIUS,
        "thickness_and_lighting": "orthographic axial, uniform vertical direct light, screw below opaque cover",
    }


def ruler_side(m: dict[str, Material]) -> list[Point3]:
    x, y = 0.354, -0.012
    box(
        "Vertical steel-backed collar rule",
        (x, y + 0.011, 0.064),
        (0.059, 0.022, 0.263),
        m["yellow"],
        0.003,
    )
    box(
        "Lower bracket bolting the gauge to the inspection platform",
        (x, 0.021, -0.065),
        (0.034, 0.038, 0.033),
        m["steel"],
        0.002,
    )
    zmarks = []
    for i in range(-5, 19):
        z = i / 100
        length = 0.024 if i % 5 == 0 else 0.014
        box(
            "Visible rule millimetric end of a centimetre tick",
            (x - 0.029 + length / 2, y - 0.0003, z),
            (length, 0.0006, 0.0012),
            m["ink"],
        )
        if i in (0, 5, 10, 15):
            text(str(i), (x + 0.016, y - 0.001, z), 0.014, m["ink"], upright=True)
        if z in HEIGHT_RULE_MARKS:
            obj = disc(
                "Scale endpoint punched on rule surface",
                (x + 0.002, y - 0.0017, z),
                0.0035,
                0.0013,
                m["ink"],
            )
            obj.rotation_euler.x = pi / 2
            zmarks.append((x + 0.002, y - 0.0023, z))
    return zmarks


def side(node: Record, role: int, m: dict[str, Material]) -> Record:
    box(
        "Shared steel gauging platform",
        (-0.017, 0.097, -0.104),
        (0.901, 0.292, 0.049),
        m["green"],
        0.007,
    )
    box(
        "Platform brass strip at adjustable vertical zero",
        (-0.019, -0.051, -0.079),
        (0.869, 0.003, 0.0033),
        m["steel"],
        0.0005,
    )
    for x in (-0.345, 0.267):
        box(
            "Fixed survey platform feet",
            (x, 0.094, -0.17),
            (0.119, 0.23, 0.094),
            m["dark"],
            0.007,
        )
    box(
        "Sectioned left guide housing",
        (-0.374, 0.067, 0.022),
        (0.138, 0.151, 0.201),
        m["green"],
        0.007,
    )
    box(
        "Staging park block",
        (-0.348, 0.052, -0.054),
        (0.122, 0.112, 0.038),
        m["dark"],
        0.006,
    )
    pin("Jade matching jig index", -0.360, 0.023, -0.033, 0.009, "jade", m)
    p = (-0.277, -0.020, 0.0)
    line_solid(
        "Exposed parked handle from the guide",
        (-0.385, -0.020, 0),
        (-0.289, -0.020, 0),
        0.013,
        m["dark"],
    )
    ball(p, node["roller_radius_m"], m["brass"])
    labels = "AB" if role == 4 else "CD"
    parts = {
        label: stop(label, node, (x, -0.499), 90, m, side=True)
        for label, x in zip(labels, (-0.093, 0.155), strict=True)
    }
    return {
        "tabs": parts,
        "roller_xyz": p,
        "ruler_xyz": ruler_side(m),
        "stage_zero_m": 0.0,
    }


def lamp(scene: Scene, role: int) -> None:
    if role == 3:
        scene.world.color = (0, 0, 0)
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
        data = bpy.data.lights.new("Axial overhead survey light", "SUN")
        data.energy = 2.3
        data.angle = 0.0
        obj = bpy.data.objects.new(data.name, data)
        bpy.context.collection.objects.link(obj)
        return
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Strength"].default_value = 0.36
    sky.inputs["Color"].default_value = (0.76, 0.83, 0.94, 1)
    for at, tar, width, w in (
        ((-1.75, -2.27, 3.16), (0, 0, 0.35), 2.7, 108),
        ((1.88, 0.81, 2.75), (0, 0, 0.57), 2.1, 68),
    ):
        light = area(at, width, w)
        light.rotation_euler = (
            (Vector(tar) - light.location).to_track_quat("-Z", "Y").to_euler()
        )


def camera(role: int, name: str) -> Object:
    target, tilt, spin, scale = CAMERAS[role]
    result = g.perspective((0, -2, 3), target, 50)
    result.name = name
    result.rotation_euler = (radians(tilt), 0, radians(spin))
    result.location = Vector(target) + result.rotation_euler.to_matrix() @ Vector(
        (0, 0, 3)
    )
    result.data.type = "ORTHO"
    result.data.ortho_scale = scale
    result.data.sensor_fit = "HORIZONTAL"
    return result


def project(scene: Scene, cam: Object, p: Point3) -> list[float]:
    q = world_to_camera_view(scene, cam, Vector(p))
    return [
        round(q.x * scene.render.resolution_x, 5),
        round((1 - q.y) * scene.render.resolution_y, 5),
    ]


def map_coords(rec: Any, fn: Callable[[Point3], list[float]]) -> Any:
    if isinstance(rec, dict):
        return {k: map_coords(value, fn) for k, value in rec.items()}
    if len(rec) == 3 and all(isinstance(c, int | float) for c in rec):
        return fn(tuple(rec))
    return [map_coords(c, fn) for c in rec]


def session(
    fixture: Record, req: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    stored = {}

    def prepare(obj: Capture) -> Scene:
        role, variant = role_state(obj.variant, obj.view.id)
        node = fixture["worlds"][variant]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.view_transform = "AgX"
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 1
        scene.render.image_settings.color_mode = "RGB"
        for field in scene.render.bl_rna.properties:
            if field.identifier.startswith("use_stamp_"):
                setattr(scene.render, field.identifier, False)
        mats = materials()
        yard(mats, role, req.extra_clutter or preset.background_clutter)
        lamp(scene, role)
        if role == 1:
            data = wax(node, mats)
        elif role == 2:
            data = head(node, mats)
        elif role == 3:
            data = overhead(node, mats)
        else:
            data = side(node, role, mats)
        camera(role, obj.view.name)
        stored[obj.variant, obj.view.id] = data | {
            "role": role,
            "world": variant,
            "device": scene.cycles.device,
            "engine": scene.render.engine,
            "orthographic": True,
            "frame_width_m": CAMERAS[role][3],
        }
        return scene

    def inspect(scene: Scene, cam: Object, cap: Capture) -> Record:
        row = stored[cap.variant, cap.view.id]
        points = {k: v for k, v in row.items() if k.endswith("_xyz")}
        if "tabs" in row:
            points["tabs"] = {
                label: {k: v for k, v in t.items() if k.endswith("_xyz")}
                for label, t in row["tabs"].items()
            }
        return row | {
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
            "witness_pixels": map_coords(points, lambda p: project(scene, cam, p)),
        }

    def finish(_root: Path, images: list[RenderedCapture]) -> Record:
        # Preserve the actual full helical body even though the source
        # inspection photos only expose its top end and a cut impression.
        records = {}
        for name, node in fixture["worlds"].items():
            verts, faces = radius_surface(node, 0, -BODY_THREADED_LENGTH)
            records[name] = {
                "mesh_vertices": len(verts),
                "mesh_quad_faces": len(faces),
                "lead_m": node["thread_pitch_m"] * len(node["end_starts_azimuths_deg"]),
                "hand": node["rising_turn_sign"],
                "engaged_length_m": BODY_THREADED_LENGTH,
                "hidden_by": "Capped stationary axial guide in the installed scene",
            }
        return {
            "stage": req.stage,
            "authored_layout": fixture,
            "helix_receipts": records,
            "captures": [
                {
                    "variant": i.capture.variant,
                    "view": i.capture.view.id,
                    "path": i.capture.relative_path.as_posix(),
                    "sha256": i.sha256,
                    "findings": i.findings,
                }
                for i in images
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
