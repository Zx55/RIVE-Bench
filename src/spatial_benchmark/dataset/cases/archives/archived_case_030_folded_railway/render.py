"""CPU render of the raised railway bridge and its omission controls."""

from argparse import ArgumentParser
from math import atan2, cos, pi, sin, sqrt, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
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
    BOARD_BOTTOM_SETBACK,
    BOARD_TOP_SETBACK,
    CAMERAS,
    CAPTURE_WORLDS,
    HALF_WIDTH,
    HINGE_Z,
    MARK_T,
    MARK_Y,
    RAIL_GAUGE,
    RAIL_HEIGHT,
    RAIL_RADIUS,
    SPAN,
    TABLE_Z,
    TIP_RULER_COUNT,
    TIP_RULER_STEP_MM,
    TIP_RULER_T,
    TIP_SETBACK,
    VIEWS,
    WORLDS,
    Leaf,
    Plan,
    layout,
)

COLORS = {
    "face": (0.54, 0.34, 0.17),
    "edge": (0.36, 0.20, 0.095),
    "ground": (0.24, 0.29, 0.17),
    "legs": (0.21, 0.16, 0.10),
    "turquoise": (0.022, 0.30, 0.28),
    "ochre": (0.45, 0.18, 0.016),
    "steel": (0.50, 0.57, 0.59),
    "hinge": (0.19, 0.22, 0.21),
    "brass": (0.14, 0.09, 0.052),
    "ties": (0.088, 0.052, 0.030),
    "floor": (0.24, 0.24, 0.22),
    "wall": (0.57, 0.59, 0.58),
    "paper": (0.72, 0.69, 0.58),
    "ink": (0.037, 0.043, 0.041),
    "shed": (0.33, 0.087, 0.066),
    "station": (0.62, 0.52, 0.23),
    "mill": (0.43, 0.45, 0.42),
    "yard": (0.075, 0.24, 0.18),
    "roof": (0.14, 0.16, 0.15),
    "roof_red": (0.19, 0.058, 0.040),
    "roof_blue": (0.065, 0.13, 0.18),
    "leaf": (0.085, 0.22, 0.074),
    "sage": (0.15, 0.24, 0.11),
    "lino": (0.27, 0.32, 0.31),
}

SLEEPER_SPACING = 0.057
RING_STEPS = 12


def palette(dressed: bool) -> dict:
    result = {n: g.material(n, c, shader="diffuse") for n, c in COLORS.items()}
    if dressed:
        tree = result["face"].node_tree
        diffuse = tree.nodes.get("Diffuse BSDF")
        position = tree.nodes.new("ShaderNodeTexCoord")
        scale = tree.nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (2.6, 31.0, 2.6)
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.4
        noise.inputs["Detail"].default_value = 3.1
        tint = tree.nodes.new("ShaderNodeValToRGB")
        tint.color_ramp.elements[0].color = (0.26, 0.134, 0.055, 1)
        tint.color_ramp.elements[1].color = (0.52, 0.322, 0.153, 1)
        tree.links.new(position.outputs["Object"], scale.inputs[0])
        tree.links.new(scale.outputs["Vector"], noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"], tint.inputs[0])
        tree.links.new(tint.outputs["Color"], diffuse.inputs["Color"])
    return result


def camera(location, target, span, *, nadir=False):
    bpy.ops.object.camera_add(location=location)
    obj = bpy.context.object
    if not nadir:
        obj.rotation_euler = (
            (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
        )
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = span
    obj.data.clip_start = 0.01
    return obj


def light(location, target, energy, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    obj = bpy.context.object
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )
    obj.data.energy = energy
    obj.data.shape = "DISK"
    obj.data.size = size


def line(name, points, surface):
    data = bpy.data.curves.new(name, type="CURVE")
    data.dimensions = "3D"
    data.resolution_u = 1
    data.bevel_depth = RAIL_RADIUS
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, xyz in zip(spline.points, points, strict=True):
        point.co = (*xyz, 1)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(surface)
    return obj


def mesh_object(name, points, faces, surface):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(surface)
    return obj


def track_point(plan: Plan, t: float) -> tuple[float, float]:
    slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(plan, plan[1:])]
    derivatives = [slopes[0], 0.0]
    derivatives.extend((a + b) / 2 for a, b in zip(slopes[1:], slopes[2:]))
    derivatives.append(slopes[-1])
    if plan[-2][0] >= 0.70:
        derivatives[-2] = slopes[-1]
    for i, ((t0, y0), (t1, y1)) in enumerate(zip(plan, plan[1:])):
        if t <= t1 + 1e-9:
            interval = t1 - t0
            f = (t - t0) / interval
            d0, d1 = derivatives[i], derivatives[i + 1]
            y = (
                (2 * f**3 - 3 * f**2 + 1) * y0
                + (-2 * f**3 + 3 * f**2) * y1
                + (f**3 - 2 * f**2 + f) * interval * d0
                + (f**3 - f**2) * interval * d1
            )
            slope = (
                (6 * f**2 - 6 * f) * ((y0 - y1) / interval)
                + (3 * f**2 - 4 * f + 1) * d0
                + (3 * f**2 - 2 * f) * d1
            )
            return y, slope
    raise ValueError(f"Track point outside path: {t}")


def leaf_block(name, leaf, t, y, h, dimensions, surface, flat, bevel=0.002):
    obj = cube(name, leaf.transform(t, y, h, flat=flat), dimensions, surface, bevel)
    if not flat:
        obj.rotation_euler.y = pi / 2
    return obj


def draw_board(leaf, flat, surface):
    corners = (
        (0, 0),
        (SPAN - BOARD_TOP_SETBACK, 0),
        (SPAN - BOARD_BOTTOM_SETBACK, -0.048),
        (0, -0.048),
    )
    points = [
        leaf.transform(t, y, h, flat=flat)
        for y in (-HALF_WIDTH, HALF_WIDTH)
        for t, h in corners
    ]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5)]
    faces.extend((i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4))
    if leaf.side < 0:
        faces = [tuple(reversed(face)) for face in faces]
    mesh_object(f"Bridge board {leaf.side}", points, faces, surface)


def draw_rail(name, leaf, plan, rail_sign, flat, surface):
    points = []
    rings = 188
    for step in range(rings):
        t = (SPAN - TIP_SETBACK) * step / (rings - 1)
        y, slope = track_point(plan, t)
        factor = sqrt(1 + slope * slope)
        center = y + rail_sign * RAIL_GAUGE * factor / 2
        for i in range(RING_STEPS):
            phi = tau * i / RING_STEPS
            points.append(
                leaf.transform(
                    t,
                    center + RAIL_RADIUS * factor * cos(phi),
                    RAIL_HEIGHT + RAIL_RADIUS * sin(phi),
                    flat=flat,
                )
            )
    faces = []
    for ring in range(rings - 1):
        start = ring * RING_STEPS
        for i in range(RING_STEPS):
            j = (i + 1) % RING_STEPS
            faces.append(
                (start + i, start + j, start + j + RING_STEPS, start + i + RING_STEPS)
            )
    faces.extend(
        (
            tuple(reversed(range(RING_STEPS))),
            tuple(range((rings - 1) * RING_STEPS, rings * RING_STEPS)),
        )
    )
    if leaf.side > 0:
        faces = [tuple(reversed(face)) for face in faces]
    rail = mesh_object(name, points, faces, surface)
    for poly in list(rail.data.polygons)[:-2]:
        poly.use_smooth = True


def draw_leaf(leaf: Leaf, flat: bool, mats: dict) -> None:
    draw_board(leaf, flat, mats["face"])
    for y, color in zip(MARK_Y, ("ochre", "turquoise"), strict=True):
        leaf_block(
            "Continuous painted bridge rim",
            leaf,
            SPAN / 2,
            y,
            0.002,
            (SPAN - 0.005, 0.038, 0.015),
            mats[color],
            flat,
        )
        for t in MARK_T:
            screw = cylinder(
                "Visible trim fastener",
                leaf.transform(t, y, RAIL_HEIGHT - 0.004, flat=flat),
                0.008,
                0.008,
                mats["brass"],
            )
            if not flat:
                screw.rotation_euler.y = pi / 2
    half_count = TIP_RULER_COUNT // 2
    for tick in range(-half_count, half_count + 1):
        length = 0.036 if tick == 0 else 0.027 if tick % 2 == 0 else 0.018
        leaf_block(
            f"Tip ruler {leaf.side} {tick}",
            leaf,
            TIP_RULER_T,
            tick * TIP_RULER_STEP_MM / 1000,
            0.001,
            (length, 0.004, 0.002),
            mats["turquoise" if tick == 0 else "brass"],
            flat,
            0,
        )

    for i, plan in enumerate(leaf.routes):
        for rail_sign in (-1, 1):
            draw_rail(
                f"Leaf {leaf.side} route {i} rail {rail_sign}",
                leaf,
                plan,
                rail_sign,
                flat,
                mats["steel"],
            )
        for k in range(1, 20):
            t = k * SLEEPER_SPACING
            y, slope = track_point(plan, t)
            tie = leaf_block(
                "Oak miniature sleeper",
                leaf,
                t,
                y,
                0.008,
                (0.020, 0.105, 0.015),
                mats["ties"],
                flat,
                0.001,
            )
            angle = -leaf.side * atan2(slope, 1)
            if flat:
                tie.rotation_euler.z = angle
            else:
                tilt = Matrix.Rotation(-atan2(slope, 1), 3, "X")
                raised = Matrix.Rotation(pi / 2, 3, "Y")
                tie.rotation_euler = (tilt @ raised).to_euler()
    for y in (-0.531, 0.531):
        leaf_block(
            "Bridge hinge leaf",
            leaf,
            0.053,
            y,
            0.008,
            (0.101, 0.095, 0.015),
            mats["hinge"],
            flat,
        )
        axle = cylinder(
            "Bridge hinge pin",
            (leaf.side * SPAN, y, HINGE_Z),
            0.016,
            0.110,
            mats["steel"],
        )
        axle.rotation_euler.x = pi / 2
        cube(
            "Fixed hinge plate",
            (leaf.side * (SPAN + 0.059), y, TABLE_Z + 0.008),
            (0.105, 0.095, 0.015),
            mats["hinge"],
            0.002,
        )
        for offset in (-0.031, 0.031):
            cylinder(
                "Countersunk fixed hinge screw",
                (leaf.side * (SPAN + 0.080), y + offset, TABLE_Z + 0.017),
                0.009,
                0.003,
                mats["steel"],
            )


def label(word, x, y, material):
    curve = bpy.data.curves.new(word, type="FONT")
    curve.body = word.upper()
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = 0.118
    obj = bpy.data.objects.new(word, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, TABLE_Z + 0.009)
    curve.materials.append(material)


def peaked_roof(x, y, length, width, base, rise, surface):
    mesh = bpy.data.meshes.new("Miniature pitched roof")
    vertices = [
        (x + a * length / 2, y + b * width / 2, base if b else base + rise)
        for a in (-1, 1)
        for b in (-1, 0, 1)
    ]
    faces = [(0, 3, 4, 1), (1, 4, 5, 2), (0, 1, 2), (3, 5, 4)]
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Miniature pitched roof", mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(surface)
    modifier = obj.modifiers.new("Sheet thickness", "SOLIDIFY")
    modifier.thickness = 0.007


def draw_building(name, side, y, mats):
    color = {
        "Engine shed": "shed",
        "Station": "station",
        "Mill": "mill",
        "Goods yard": "yard",
    }[name]
    x = side * 2.83
    widths = {"Engine shed": 0.29, "Station": 0.25, "Mill": 0.33, "Goods yard": 0.32}
    width = widths[name]
    cube(
        f"Model {name.lower()}",
        (x, y, TABLE_Z + 0.088),
        (0.49, width, 0.176),
        mats[color],
        0.002,
    )
    roofs = {
        "Engine shed": "roof_red",
        "Station": "roof_blue",
        "Mill": "roof",
        "Goods yard": "roof_red",
    }
    peaked_roof(x, y, 0.54, width + 0.045, TABLE_Z + 0.173, 0.076, mats[roofs[name]])
    for yo in (-0.058, 0.058):
        cube(
            "Model inset window",
            (x - side * 0.247, y + yo, TABLE_Z + 0.118),
            (0.007, 0.042, 0.046),
            mats["paper"],
            0.001,
        )
    cube(
        "Model track portal",
        (x - side * 0.248, y, TABLE_Z + 0.044),
        (0.007, 0.088, 0.088),
        mats["ink"],
        0.001,
    )
    if name == "Mill":
        cube(
            "Model mill chimney",
            (x + 0.13, y + 0.083, TABLE_Z + 0.224),
            (0.071, 0.071, 0.102),
            mats["shed"],
            0.002,
        )
    if name == "Station":
        cube(
            "Model station platform",
            (x - side * 0.38, y + 0.095, TABLE_Z + 0.021),
            (0.33, 0.057, 0.042),
            mats["paper"],
            0.003,
        )
    markers_y = y + (0.194 if y > 0 else -0.194)
    markers_x = x - side * 0.55
    cube(
        "Printed layout name card",
        (markers_x, markers_y, TABLE_Z + 0.004),
        (0.82, 0.133, 0.008),
        mats["paper"],
        0.002,
    )
    label(name, markers_x, markers_y, mats["ink"])


def draw_fixed(side, terminals, mats):
    center = side * 2.14
    cube(
        "Fixed plywood layout table",
        (center, 0, TABLE_Z - 0.035),
        (2.08, 2 * HALF_WIDTH, 0.070),
        mats["face"],
        0.004,
    )
    cube(
        "Modelled ground",
        (side * 2.59, 0, TABLE_Z + 0.001),
        (1.12, 1.16, 0.005),
        mats["ground"],
        0.004,
    )
    for y, color in ((-0.617, "ochre"), (0.617, "turquoise")):
        cube(
            "Painted fixed rim",
            (center, y, TABLE_Z + 0.002),
            (2.08, 0.038, 0.015),
            mats[color],
            0.002,
        )
    for x in (1.26, 2.98):
        for y in (-0.52, 0.52):
            cube(
                "Fixed table trestle",
                (side * x, y, 0.457),
                (0.075, 0.077, 0.914),
                mats["legs"],
                0.003,
            )
    for y, name in zip((-0.36, 0.35), terminals, strict=True):
        for rail_sign in (-1, 1):
            rail_y = y + rail_sign * RAIL_GAUGE / 2
            line(
                f"Approach {side} {name} rail {rail_sign}",
                [
                    (side * SPAN, rail_y, TABLE_Z + RAIL_HEIGHT),
                    (side * 2.59, rail_y, TABLE_Z + RAIL_HEIGHT),
                ],
                mats["steel"],
            )
        for k in range(1, 27):
            cube(
                "Fixed oak sleeper",
                (side * (SPAN + k * SLEEPER_SPACING), y, TABLE_Z + 0.008),
                (0.020, 0.105, 0.015),
                mats["ties"],
                0.001,
            )
        draw_building(name, side, y, mats)


def draw_spare(mats):
    x, y, z = -0.34, 1.83, 0.84
    cube(
        "Independent workshop bench",
        (x, y, z - 0.045),
        (1.76, 1.61, 0.090),
        mats["edge"],
        0.012,
    )
    for ax in (-0.75, 0.75):
        for ay in (-0.66, 0.66):
            cube(
                "Workshop bench leg",
                (x + ax, y + ay, (z - 0.08) / 2),
                (0.085, 0.085, z - 0.08),
                mats["legs"],
                0.003,
            )
    spare_z = z + 0.048
    cube(
        "Loose unhinged spare plywood",
        (x, y, z + 0.024),
        (SPAN, 2 * HALF_WIDTH, 0.048),
        mats["face"],
        0.004,
    )
    cube(
        "Loose spare ochre mark",
        (x, y - 0.617, spare_z + 0.003),
        (SPAN, 0.038, 0.015),
        mats["ochre"],
        0.002,
    )
    for rail_sign in (-1, 1):
        rail_y = y - 0.30 + rail_sign * RAIL_GAUGE / 2
        line(
            "Straight spare rail",
            [
                (x - SPAN / 2, rail_y, spare_z + RAIL_HEIGHT),
                (x + SPAN / 2, rail_y, spare_z + RAIL_HEIGHT),
            ],
            mats["steel"],
        )
    for k in range(1, 20):
        cube(
            "Spare oak sleeper",
            (x - SPAN / 2 + k * SLEEPER_SPACING, y - 0.30, spare_z + 0.008),
            (0.020, 0.105, 0.015),
            mats["ties"],
            0.001,
        )


def dress(mats):
    for side in (-1, 1):
        for step, (x, y, radius) in enumerate(
            ((2.89, -0.074, 0.059), (2.66, 0.015, 0.043), (3.03, 0.095, 0.065))
        ):
            world_x = side * x
            cube(
                "Clutter model park base",
                (world_x, y, TABLE_Z + 0.010),
                (0.11, 0.11, 0.014),
                mats["sage"],
                0.006,
            )
            cylinder(
                "Clutter model tree trunk",
                (world_x, y, TABLE_Z + 0.064),
                0.010,
                0.105,
                mats["edge"],
            )
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=radius,
                location=(world_x, y, TABLE_Z + 0.131),
            )
            crown = bpy.context.object
            crown.name = "Clutter model tree foliage"
            crown.scale.z = 1.30
            crown.data.materials.append(mats["leaf"] if step % 2 == 0 else mats["sage"])
    for i, (x, y, tint) in enumerate(
        ((0.397, 2.25, "sage"), (0.40, 2.39, "roof_blue"), (0.25, 2.52, "roof_red"))
    ):
        heights = (0.106, 0.088, 0.073)
        h = heights[i]
        cylinder("Clutter lidded paint tin", (x, y, 0.84 + h / 2), 0.050, h, mats[tint])
        cylinder(
            "Clutter paint tin lid", (x, y, 0.842 + h), 0.054, 0.011, mats["hinge"]
        )
    cube(
        "Clutter bench offcut",
        (-1.09, 2.17, 0.852),
        (0.14, 0.47, 0.024),
        mats["edge"],
        0.004,
    )
    brush = cube(
        "Clutter paintbrush handle",
        (-0.97, 2.44, 0.854),
        (0.19, 0.025, 0.024),
        mats["roof_red"],
        0.006,
    )
    brush.rotation_euler.z = -0.48
    bristles = cube(
        "Clutter paintbrush bristles",
        (-0.854, 2.38, 0.854),
        (0.066, 0.043, 0.017),
        mats["ties"],
        0.003,
    )
    bristles.rotation_euler.z = -0.48
    cube(
        "Clutter closed tool cabinet",
        (0.58, 2.90, 0.45),
        (1.04, 0.46, 0.90),
        mats["lino"],
        0.009,
    )
    for z in (0.24, 0.48, 0.72):
        cube(
            "Clutter cabinet drawer",
            (0.58, 2.66, z),
            (0.97, 0.032, 0.197),
            mats["lino"],
            0.005,
        )
        cube(
            "Clutter cabinet handle",
            (0.58, 2.635, z + 0.024),
            (0.14, 0.022, 0.022),
            mats["hinge"],
            0.003,
        )
    for x, side in ((-3.60, -1), (3.60, 1)):
        cube(
            "Clutter room shelving top",
            (x, -0.75, 1.77),
            (0.29, 0.98, 0.042),
            mats["edge"],
            0.004,
        )
        for i in range(4):
            folder = cube(
                "Clutter workshop stock box",
                (x, -1.08 + 0.22 * i, 1.89),
                (0.22, 0.16, 0.21),
                mats[("paper", "lino", "leaf", "paper")[i]],
                0.006,
            )
            folder.rotation_euler.z = side * 0.04 * i


def scene_frame(preset: RenderPreset, world: str, flat: bool) -> bpy.types.Scene:
    state = g.scene()
    g.configure_render(
        state, preset.width, preset.height, preset.threads, preset.samples
    )
    state.view_settings.exposure = -0.54
    state.world.use_nodes = True
    backdrop = state.world.node_tree.nodes.get("Background")
    backdrop.inputs[0].default_value = (0.48, 0.53, 0.58, 1)
    backdrop.inputs[1].default_value = 0.31
    mats = palette(preset.background_clutter)
    floor = "lino" if preset.background_clutter else "floor"
    cube("Room floor", (0, 0, -0.051), (12, 8, 0.10), mats[floor], 0)
    cube("Workshop side wall", (0, 3.55, 1.50), (12, 0.12, 3.00), mats["wall"], 0)
    cube(
        "Painted baseboard", (0, 3.47, 0.056), (12, 0.035, 0.111), mats["paper"], 0.002
    )
    cube("Workshop back wall", (4.45, 0, 1.50), (0.12, 8, 3.00), mats["wall"], 0)
    cube("Workshop front wall", (-4.45, 0, 1.50), (0.12, 8, 3.00), mats["wall"], 0)
    west, east, west_terminals, east_terminals = layout(world)
    draw_fixed(-1, west_terminals, mats)
    draw_fixed(1, east_terminals, mats)
    draw_leaf(west, flat, mats)
    draw_leaf(east, flat, mats)
    draw_spare(mats)
    if preset.background_clutter:
        dress(mats)
    light((0, -0.65, 3.15), (0, 0, 0.8), 580, 3.0)
    light((-3.0, -1.0, 2.75), (-1.0, 0, 1.2), 380, 2.4)
    light((2.9, 0.0, 2.85), (1.0, 0, 1.0), 400, 2.4)
    light((0, 2.9, 2.7), (0, 0.65, 0.9), 250, 2.0)
    return state


def configure_capture(
    state: bpy.types.Scene, role: str, width: int
) -> bpy.types.Object:
    location, target, span, size = CAMERAS[role]
    cam = camera(location, target, span, nadir=role in ("overview", "oracle"))
    cam.name = role
    state.render.resolution_x, state.render.resolution_y = [
        round(dimension * width / 1050) for dimension in size
    ]
    return cam


def to_iz(point) -> list[int]:
    return [round(v * 1_000_000) for v in point]


def measured_geometry(state: bpy.types.Scene) -> Record:
    bpy.context.view_layer.update()
    rails, approaches, supports = {}, {}, {}
    for obj in state.objects:
        if obj.name.startswith("Leaf "):
            vertices = obj.data.vertices
            rings = len(vertices) // RING_STEPS
            rails[obj.name] = [
                to_iz(
                    sum(
                        [
                            obj.matrix_world @ vertices[station * RING_STEPS + k].co
                            for k in range(RING_STEPS)
                        ],
                        Vector(),
                    )
                    / RING_STEPS
                )
                for station in range(rings)
            ]
        if obj.name.startswith("Approach "):
            approaches[obj.name] = [
                to_iz(obj.matrix_world @ p.co.xyz) for p in obj.data.splines[0].points
            ]
        if obj.name.startswith(
            (
                "Bridge hinge pin",
                "Bridge board ",
                "Fixed plywood",
                "Clutter ",
                "Tip ruler ",
            )
        ):
            vertices = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
            supports[obj.name] = [to_iz(v) for v in vertices]
    return {"rails_um": rails, "approaches_um": approaches, "structures_um": supports}


def session(
    layout_record: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    recorded = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        world = CAPTURE_WORLDS[capture.variant]
        tag = world, capture.private
        if active != tag:
            active = tag
            state = scene_frame(preset, world, capture.private)
            pose = "flat" if capture.private else "raised"
            recorded.setdefault(capture.variant, {})[pose] = measured_geometry(state)
        configure_capture(state, capture.view.name, preset.width)
        return state

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_worlds": CAPTURE_WORLDS,
            "authored_layout": layout_record,
            "evaluated_geometry": recorded,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "private": row.capture.private,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, finish_pool=finish)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--world", choices=WORLDS, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()
    for role in args.views:
        preset = RenderPreset(1050, 922, args.samples, args.threads, args.dressed)
        state = scene_frame(preset, args.world, role == "oracle")
        cam = configure_capture(state, role, preset.width)
        g.render(state, cam, args.dest / f"{role}.png")


if __name__ == "__main__":
    main()
