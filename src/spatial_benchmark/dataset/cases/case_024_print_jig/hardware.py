"""Construct the actual stop, gear and keyed press meshes."""

from collections.abc import Sequence
from math import acos, asin, atan2, cos, hypot, pi, sin, tan

import bpy
from bpy.types import Material, Mesh, Object

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    ANCHORS,
    ARM_Z,
    BOLT_TOP,
    CRANK_OFFSET,
    FACE_BOTTOM,
    FACE_RADIUS,
    INPUT_X,
    MODULE,
    PAD_TOP,
    PIN_RADIUS,
    PRESS_UNDERSIDE,
    SLOT_HALF_WIDTH,
    SLOT_RADIUS,
    World,
)

Point = tuple[float, float]
Spans = tuple[tuple[float, float], tuple[float, float], tuple[float, float]]

PALETTE = {
    "gear brass": (0.61, 0.37, 0.103),
    "gear nickel": (0.39, 0.45, 0.44),
    "gear hub": (0.29, 0.34, 0.32),
    "silver anchor": (0.45, 0.57, 0.62),
    "brass anchor": (0.74, 0.45, 0.08),
    "bearing edge": (0.062, 0.071, 0.065),
    "slot base": (0.037, 0.045, 0.048),
    "chassis": (0.16, 0.219, 0.194),
    "painted cover": (0.22, 0.285, 0.251),
    "stamp ring": (0.52, 0.135, 0.071),
    "arm": (0.18, 0.29, 0.32),
    "charcoal": (0.12, 0.135, 0.123),
    "fixture": (0.32, 0.335, 0.31),
    "A": (0.21, 0.34, 0.11),
    "B": (0.52, 0.073, 0.054),
    "C": (0.065, 0.23, 0.43),
    "D": (0.68, 0.425, 0.137),
    "paper": (0.74, 0.69, 0.55),
    "black ink": (0.032, 0.029, 0.034),
    "warm wood": (0.40, 0.23, 0.118),
    "plywood": (0.45, 0.355, 0.215),
    "cloth": (0.41, 0.31, 0.23),
    "canvas": (0.55, 0.45, 0.36),
    "cabinet": (0.12, 0.147, 0.143),
}


def mm(values: Sequence[float]) -> tuple[float, ...]:
    return tuple(float(value) / 1000 for value in values)


def block(name: str, spans: Spans, material: Material, bevel: float = 0) -> Object:
    return cube(
        name,
        mm([(a + b) / 2 for a, b in spans]),
        mm([b - a for a, b in spans]),
        material,
        bevel / 1000,
    )


def round_part(
    name: str,
    point: Point,
    base: float,
    top: float,
    radius: float,
    mat: Material,
    vertices: int = 96,
) -> Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius / 1000,
        depth=(top - base) / 1000,
        location=mm((*point, (base + top) / 2)),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def prism(
    name: str, points: Sequence[Point], base: float, top: float, mat: Material
) -> Object:
    size = len(points)
    vertices = [mm((*point, z)) for z in (base, top) for point in points]
    faces = [tuple(reversed(range(size))), tuple(range(size, 2 * size))]
    faces.extend(
        (i, (i + 1) % size, (i + 1) % size + size, i + size) for i in range(size)
    )
    mesh: Mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def fastener(
    name: str,
    point: Point,
    top: float,
    radius: float,
    mat: Material,
    dark: Material,
    *,
    brass: bool = False,
) -> None:
    x, y = point
    kind = 6 if brass else 96
    base = round_part(name, point, top - 6, top, radius, mat, kind)
    base.rotation_euler.z = pi / 6 if brass else 0.0
    mark = block(
        name + " slot",
        ((x - 0.58 * radius, x + 0.58 * radius), (y - 1.2, y + 1.2), (top, top + 0.15)),
        dark,
    )
    mark.rotation_euler.z = pi / 7


def polar(radius: float, angle: float) -> Point:
    return radius * cos(angle), radius * sin(angle)


def gear_points(teeth: int, initial_angle: float) -> tuple[Point, ...]:
    pitch = MODULE * teeth / 2
    root = pitch - 1.25 * MODULE
    outside = pitch + MODULE
    base = pitch * cos(pi / 9)
    first = max(base, root)
    contact = tan(pi / 9) - pi / 9
    samples = []
    half_period = pi / teeth
    for i in range(6):
        radius = first + (outside - first) * i / 5
        p = acos(base / radius)
        half_angle = 0.95 * half_period / 2 + contact - tan(p) + p
        samples.append((radius, half_angle))

    points = []
    root_angle = samples[0][1]
    for tooth in range(teeth):
        axis = 2 * tooth * half_period + initial_angle
        shape = [
            (root, -half_period),
            (root, -root_angle),
            *((r, -a) for r, a in samples),
            *reversed(samples),
            (root, root_angle),
        ]
        points.extend(polar(r, axis + a) for r, a in shape)
    return tuple(points)


def drivetrain(world: World, mats: dict[str, Material]) -> None:
    block(
        "Bearing drive bed", ((-157, 877), (-315, 313), (15, 35)), mats["chassis"], 11
    )
    block(
        "Open gearbox bottom",
        ((-148, 868), (-295, 295), (35, 39)),
        mats["slot base"],
        8,
    )
    for y in (-300, 300):
        block(
            "Lift-off lid flange",
            ((-157, 877), (y - 10, y + 10), (37, 85)),
            mats["painted cover"],
            3,
        )
    for x in (-150, 870):
        for y in (-279, 279):
            fastener(
                "Flange screw", (x, y), 85, 12, mats["gear nickel"], mats["charcoal"]
            )
    end = len(world.teeth) - 1
    for index, (x, count) in enumerate(
        zip(world.gear_centers(), world.teeth, strict=True)
    ):
        root_pitch = count * MODULE / 2
        base = mats["gear brass" if index in (0, end) else "gear nickel"]
        shade = mats["brass anchor" if index in (0, end) else "gear hub"]
        shape = [(x + a, b) for a, b in gear_points(count, (index % 2) * pi / count)]
        prism(f"Drive gear {index + 1} · {count} teeth", shape, 48, 72, base)
        round_part("Shouldered wheel boss", (x, 0), 72, 78, root_pitch * 0.57, base)
        round_part("Clamped hub", (x, 0), 78, 82, root_pitch * 0.25, shade)
        fastener(
            "Clamping spindle",
            (x, 0),
            87,
            16,
            shade,
            mats["charcoal"],
            brass=index in (0, end),
        )


def slot_outline(ccw: bool) -> tuple[Point, ...]:
    outer = SLOT_RADIUS + SLOT_HALF_WIDTH
    inner = SLOT_RADIUS - SLOT_HALF_WIDTH
    sign = 1 if ccw else -1

    def arc(radius: float, reverse: bool) -> list[Point]:
        angular_end = asin(PIN_RADIUS / radius)
        path = [
            polar(radius, -angular_end + (pi / 2 + 2 * angular_end) * i / 96)
            for i in range(97)
        ]
        return list(reversed(path)) if reverse else path

    points = [(INPUT_X + x, sign * y) for x, y in arc(outer, False) + arc(inner, True)]
    return tuple(points if ccw else reversed(points))


def cut_body(body: Object, tool: Object, description: str) -> None:
    modification = body.modifiers.new(description, "BOOLEAN")
    modification.object = tool
    modification.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=modification.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def drive_crank(world: World, mats: dict[str, Material]) -> None:
    offset = CRANK_OFFSET
    base = ((648, 1000), (-154, 154))
    bottom = block(
        "Crank gearbox plinth", (*base, (8 + offset, 32 + offset)), mats["chassis"], 12
    )
    well = block(
        "Crank slot well", (*base, (32 + offset, 44 + offset)), mats["slot base"], 8
    )
    cap = block(
        "Machined cover and exact stop walls",
        ((650, 998), (-152, 152), (55 + offset, 76 + offset)),
        mats["painted cover"],
        7,
    )
    tool = prism(
        "Arc cutter",
        slot_outline(world.slot_ccw),
        50 + offset,
        82 + offset,
        mats["slot base"],
    )
    cut_body(cap, tool, "Pin travels in a real slotted opening")
    for member in (bottom, well, cap):
        hole = round_part(
            "Shaft bore cutter", (INPUT_X, 0), 48, 157, 16, mats["chassis"]
        )
        cut_body(member, hole, "Common input spindle bore")
    for x in (674, 979):
        for y in (-127, 127):
            fastener(
                "Cover bolt",
                (x, y),
                78 + offset,
                10,
                mats["gear nickel"],
                mats["charcoal"],
            )

    start = INPUT_X + SLOT_RADIUS
    round_part(
        "Continuous input shaft", (INPUT_X, 0), 78, 83 + offset, 14, mats["gear hub"]
    )
    round_part(
        "Fixed crank bearing",
        (INPUT_X, 0),
        71 + offset,
        83 + offset,
        35,
        mats["bearing edge"],
    )
    round_part(
        "Crank spindle",
        (INPUT_X, 0),
        83 + offset,
        105 + offset,
        24,
        mats["gear nickel"],
    )
    block(
        "Brass crank arm",
        ((INPUT_X, start), (-7, 7), (93 + offset, 105 + offset)),
        mats["gear brass"],
        2,
    )
    round_part(
        "Actual steel stop pin",
        (start, 0),
        56 + offset,
        116 + offset,
        PIN_RADIUS,
        mats["gear hub"],
    )
    round_part(
        "Turn the brass grip",
        (start, 0),
        104 + offset,
        127 + offset,
        18,
        mats["gear brass"],
        8,
    )
    fastener(
        "Grip cap",
        (start, 0),
        130 + offset,
        14,
        mats["brass anchor"],
        mats["charcoal"],
        brass=True,
    )


def lettering(text: str, point: Point, top: float, mat: Material) -> None:
    curve = bpy.data.curves.new(f"Pad stencil {text}", type="FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = 0.047
    obj = bpy.data.objects.new(curve.name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = mm((*point, top))
    obj.rotation_euler.z = pi
    curve.materials.append(mat)


def platen(world: World, mats: dict[str, Material], arm: bool) -> None:
    bridge = block(
        "Press carriage bridge",
        ((-484, 478), (-440, 431), (PRESS_UNDERSIDE, 101)),
        mats["chassis"],
        4,
    )
    for y in (-392, 392):
        block(
            "Workshop press foot",
            ((-447, 445), (y - 30, y + 30), (0, PRESS_UNDERSIDE)),
            mats["chassis"],
            5,
        )
    rim = block(
        "Wood press rim", ((-461, 459), (-437, 434), (101, 104)), mats["plywood"], 1
    )
    plate = mats["plywood" if arm else "fixture"]
    depth = 107 if arm else 114
    insert = block("Seated platen", ((-424, 424), (-416, 416), (104, depth)), plate, 5)
    for member in (bridge, rim, insert):
        hole = round_part(
            "Output bushing bore cutter", (0, 0), 87, 121, 31, mats["chassis"]
        )
        cut_body(member, hole, "The continuous output shaft passes up from the gear")
    round_part("Continuous output shaft", (0, 0), 78, 121, 29, mats["gear hub"])
    for side in (-1, 1):
        block(
            "Plate rail",
            ((-423, 423), (side * 421 - 2, side * 421 + 2), (104, 110)),
            mats["gear hub"],
        )
    for i, mark in enumerate(ANCHORS):
        color = mats["brass anchor" if i == 0 else "silver anchor"]
        fastener(
            "Fixed brass hex" if i == 0 else "Fixed steel screw",
            mark,
            BOLT_TOP,
            25,
            color,
            mats["charcoal"],
            brass=i == 0,
        )
    for x, y in ((-405, -346), (399, 341)):
        fastener(
            "Small frame screw", (x, y), 113, 9, mats["gear nickel"], mats["charcoal"]
        )
    round_part(
        "Removable column socket trim", (0, 0), depth, 117, 47, mats["bearing edge"]
    )
    round_part("Column center plug", (0, 0), 117, 124, 36, mats["gear hub"], 8)

    if not arm:
        for pad in world.pads:
            x0, x1, y0, y1 = pad.edges()
            block(
                f"Pad {pad.label}",
                ((x0, x1), (y0, y1), (depth, PAD_TOP)),
                mats[pad.label],
                1,
            )
            x, y = pad.center
            lettering(pad.label, (x, y + 38), PAD_TOP + 0.2, mats["paper"])
        return

    x, y = map(float, world.initial_tip())
    round_part("Arm lift column", (0, 0), 120, ARM_Z + 15, 29, mats["charcoal"])
    arm_obj = cube(
        "Raised stamping arm",
        mm((x / 2, y / 2, ARM_Z)),
        mm((hypot(x, y), 40, 24)),
        mats["arm"],
        0.006,
    )
    arm_obj.rotation_euler.z = atan2(y, x)
    round_part(
        "Keyed pressure collar",
        (0, 0),
        ARM_Z - 13,
        ARM_Z + 25,
        34,
        mats["silver anchor"],
        8,
    )
    fastener(
        "Press pivot cap", (0, 0), ARM_Z + 28, 23, mats["gear nickel"], mats["charcoal"]
    )
    round_part(
        "Stamp face and equal-radius cylinder",
        (x, y),
        FACE_BOTTOM,
        ARM_Z + 17,
        FACE_RADIUS,
        mats["stamp ring"],
    )
    round_part(
        "Stamp carrier cap", (x, y), ARM_Z + 17, ARM_Z + 21, 15, mats["bearing edge"]
    )


def brayer(name: str, left: Point, mats: dict[str, Material]) -> None:
    x, y = left
    for dy in (-29, 29):
        cube(
            "Roller fork",
            mm((x + 32, y + dy, 25)),
            mm((59, 6, 7)),
            mats["gear nickel"],
            0.002,
        )
    handle = cylinder(
        name + " wood handle", mm((x - 31, y, 21)), 0.018, 0.11, mats["warm wood"]
    )
    handle.rotation_euler.y = pi / 2
    roller = cylinder(
        name + " roller", mm((x + 63, y, 22)), 0.022, 0.064, mats["black ink"]
    )
    roller.rotation_euler.x = pi / 2


def prop_set(
    role: int, realistic: bool, extra: bool, mats: dict[str, Material]
) -> list[str]:
    if not realistic:
        return []

    if role == 1:
        prop = ((625, 639), (-139, 122), (0, 20))
        block("Wood pen drawer edge", prop, mats["warm wood"], 3)
        if extra:
            block(
                "Ink mixing knife handle",
                ((1004, 1030), (-125, 98), (0, 11)),
                mats["black ink"],
                4,
            )
            block(
                "Proof paper strip", ((995, 1020), (101, 157), (0, 3)), mats["paper"], 1
            )
        return ["pen drawer", *(("ink knife", "paper slip") if extra else ())]

    if role == 2:
        brayer("Used brayer", (291, -389), mats)
        if extra:
            block(
                "Folded cotton rag",
                ((-171, -58), (343, 445), (0, 12)),
                mats["canvas"],
                8,
            )
            round_part("Felt wiping roll", (533, 373), 0, 18, 27, mats["cloth"])
            block(
                "Old proof-paper stack",
                ((682, 845), (324, 441), (0, 7)),
                mats["paper"],
                3,
            )
        return [
            "brayer",
            *(("cotton rag", "felt roll", "proof papers") if extra else ()),
        ]

    block("Workshop towel", ((-556, -473), (-336, -80), (0, 11)), mats["canvas"], 10)
    if extra:
        block(
            "Scrap linoleum sheet",
            ((475, 588), (45, 262), (0, 6)),
            mats["black ink"],
            2,
        )
        block(
            "Old wood block", ((476, 596), (-371, -249), (0, 20)), mats["warm wood"], 4
        )
        brayer("Small drying brayer", (-281, 464), mats)
    return [
        "towel",
        *(("linoleum sheet", "stamping block", "second brayer") if extra else ()),
    ]


def materials(realistic: bool) -> dict[str, Material]:
    mats = {
        key: g.material(key, shade, shader="diffuse") for key, shade in PALETTE.items()
    }
    wood = mats["warm wood"]
    if realistic:
        nodes = wood.node_tree.nodes
        links = wood.node_tree.links
        shader = next(node for node in nodes if node.type == "BSDF_DIFFUSE")
        uv = nodes.new("ShaderNodeTexCoord")
        coord = nodes.new("ShaderNodeVectorMath")
        coord.operation = "MULTIPLY"
        coord.inputs[1].default_value = (5.0, 73.0, 14.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 5
        noise.inputs["Detail"].default_value = 3
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.19
        ramp.color_ramp.elements[0].color = (0.135, 0.057, 0.021, 1)
        ramp.color_ramp.elements[1].position = 0.77
        ramp.color_ramp.elements[1].color = (0.52, 0.325, 0.153, 1)
        links.new(uv.outputs["Object"], coord.inputs[0])
        links.new(coord.outputs[0], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs[0])
        links.new(ramp.outputs["Color"], shader.inputs["Color"])
    return mats
