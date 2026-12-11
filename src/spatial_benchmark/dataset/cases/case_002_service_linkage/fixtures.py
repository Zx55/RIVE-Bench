"""Solid models for the depth-separated linkages, guide, and witness cassette."""

from __future__ import annotations

from math import atan2, hypot

import bpy

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_002_service_linkage.layout import (
    OPTIONS,
    PUCK_RADIUS,
    SHOE_HOME,
    SHOE_X_HALF,
    SHOE_Y_HALF,
    SHOE_Y_OFFSET,
    TRAY_FRAME,
    UPPER_FRAME,
)

Obj = bpy.types.Object
Mat = bpy.types.Material
Point = tuple[float, float]
Vec = tuple[float, float, float]
Palette = dict[str, Mat]
MARK_COLORS = ("gold", "cyan", "purple", "ivory")
TRAY_COLORS = ("berry", "azure", "ochre", "olive")
METER_XY = {1: (30, -137), 2: (37, -151), 3: (44, -223), 5: (-174, -159)}
PUCK_COLOR = dict(zip(OPTIONS, ("red", "blue", "amber", "green"), strict=True))
COLORS = {
    "floor": (0.352, 0.317, 0.268),
    "floor_seam": (0.24, 0.21, 0.17),
    "mat": (0.18, 0.21, 0.21),
    "black": (0.037, 0.046, 0.049),
    "panel": (0.22, 0.29, 0.32),
    "deck": (0.34, 0.39, 0.39),
    "steel": (0.54, 0.58, 0.60),
    "rail": (0.28, 0.33, 0.35),
    "gold": (0.70, 0.37, 0.072),
    "cyan": (0.046, 0.42, 0.48),
    "purple": (0.31, 0.083, 0.49),
    "ivory": (0.83, 0.85, 0.73),
    "berry": (0.57, 0.053, 0.29),
    "azure": (0.053, 0.28, 0.53),
    "ochre": (0.70, 0.49, 0.110),
    "olive": (0.30, 0.40, 0.12),
    "shoe": (0.48, 0.19, 0.089),
    "red": (0.73, 0.056, 0.060),
    "blue": (0.053, 0.20, 0.73),
    "amber": (0.96, 0.37, 0.021),
    "green": (0.052, 0.43, 0.17),
    "spruce": (0.29, 0.16, 0.083),
    "linen": (0.31, 0.36, 0.33),
}
NEUTRALS = {
    "floor",
    "floor_seam",
    "mat",
    "black",
    "panel",
    "deck",
    "steel",
    "rail",
    "spruce",
    "linen",
}


def palette(graybox: bool) -> Palette:
    output = {}
    for name, color in COLORS.items():
        if graybox and name in NEUTRALS:
            color = (sum(color) / 3,) * 3
        material = bpy.data.materials.new(name.title())
        material.diffuse_color = (*color, 1)
        material.use_nodes = True
        surface = material.node_tree.nodes.get("Principled BSDF")
        surface.inputs["Base Color"].default_value = (*color, 1)
        surface.inputs["Roughness"].default_value = 0.57
        surface.inputs["Metallic"].default_value = (
            0.29 if name in {"steel", "rail"} and not graybox else 0.0
        )
        output[name] = material
    return output


def mm(v: Vec) -> Vec:
    return tuple(x / 1000 for x in v)


def solid(name: str, lo: Vec, hi: Vec, mat: Mat, bevel: float = 2) -> Obj:
    midpoint = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    sizes = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, mm(midpoint), mm(sizes), mat, bevel=bevel / 1000)


def disc(name: str, p: Vec, r: float, h: float, mat: Mat) -> Obj:
    return cylinder(name, mm(p), r / 1000, h / 1000, mat)


def connector(name: str, a: Point, b: Point, z: float, mat: Mat) -> Obj:
    obj = cube(
        name,
        mm(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z)),
        mm((hypot(b[0] - a[0], b[1] - a[1]), 33, 12)),
        mat,
        bevel=0.004,
    )
    obj.rotation_euler.z = atan2(b[1] - a[1], b[0] - a[0])
    return obj


def bolt(name: str, x: float, y: float, z: float, p: Palette) -> None:
    disc(name, (x, y, z), 9, 3, p["steel"])
    solid(
        "Slotted bolt drive",
        (x - 4.5, y - 1.05, z + 1),
        (x + 4.5, y + 1.05, z + 1.65),
        p["black"],
        0.3,
    )


def identify(
    prefix: str,
    points: tuple[Point, ...],
    z: float,
    colors: tuple[str, ...],
    p: Palette,
) -> dict[str, Vec]:
    witness = {}
    for idx, (xy, color) in enumerate(zip(points, colors, strict=True)):
        x, y = xy
        name = f"{prefix} {idx + 1} {color}"
        if idx == 1:
            disc(name, (x, y, z + 1.4), 13, 2.8, p[color])
        else:
            dx, dy = (14, 14) if idx == 0 else (18, 9)
            solid(name, (x - dx, y - dy, z), (x + dx, y + dy, z + 2.8), p[color], 0.8)
        witness[name] = (x, y, z + 2.8)
    return witness


def ruler(role: int, z: float, p: Palette) -> dict[str, Vec]:
    x, y = METER_XY[role]
    solid("Machinist rule", (x - 23, y - 18, z), (x + 543, y + 23, z + 3.5), p["black"])
    for i in range(0, 521, 10):
        if i not in {0, 250, 500}:
            hi = 16 if i % 50 == 0 else 9
            solid(
                "Etched scale tick",
                (x + i - 0.75, y - 1, z + 3.5),
                (x + i + 0.75, y + hi, z + 3.9),
                p["steel"],
                0,
            )
    marks = {}
    for i in range(3):
        pos = x + 250 * i
        solid(
            "Major engraved tick",
            (pos - 1, y + 3, z + 3.5),
            (pos + 1, y + 18, z + 4),
            p["steel"],
            0,
        )
        name = f"Rule {i + 1}"
        disc(name, (pos, y, z + 4), 4.2, 0.9, p["ivory"])
        marks[name] = (pos, y, z + 4.45)
    return marks


def isolated_link(world: Record, role: int, p: Palette) -> dict[str, Vec]:
    length = world["square_link" if role == 1 else "round_link"]
    solid(
        "Machinist inspection tray", (-133, -200, 750), (735, 200, 825), p["rail"], 10
    )
    solid("Fiber bedside mat", (-116, -180, 825), (718, 181, 830), p["mat"])
    connector("Detached fixed-length bar", (0, 0), (length, 0), 845, p["steel"])
    for x in (0, length):
        disc("Rod-end eye flange", (x, 0, 842), 32, 22, p["steel"])
    if role == 1:
        solid("Square link head", (-17, -17, 851), (17, 17, 856), p["gold"])
        head = "Square link head"
    else:
        disc("Round link head", (0, 0, 854), 18, 5, p["cyan"])
        head = "Round link head"
    disc("Elbow link hole", (length, 0, 854), 14, 4, p["black"])
    for x, y in ((-92, 145), (690, 145), (-92, -156), (690, -156)):
        bolt("Inspection tray rivet", x, y, 832, p)
    return {head: (0, 0, 857), "Elbow link hole": (length, 0, 856)} | ruler(
        role, 831, p
    )


def fixed_deck(z: float, p: Palette) -> dict[str, Vec]:
    for x in (-145, 948):
        solid(
            "Fixed longitudinal frame rail",
            (x - 24, -335, z - 36),
            (x + 24, 382, z),
            p["rail"],
            7,
        )
        for y in (-280, 330):
            solid(
                "Vertical-registry datum pedestal",
                (x - 23, y - 23, z),
                (x + 23, y + 23, z + 6),
                p["steel"],
                4,
            )
    return identify("Upper frame", UPPER_FRAME, z + 6, MARK_COLORS, p)


def cut_round(obj: Obj, x: float, y: float, z: float, r: float, p: Palette) -> None:
    tool = disc("Cap-bore machining jig", (x, y, z), r, 70, p["black"])
    operation = obj.modifiers.new("Axis opening", "BOOLEAN")
    operation.operation = "DIFFERENCE"
    operation.object = tool
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=operation.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def upper_fixture(record: Record, p: Palette) -> dict[str, Vec]:
    world = record["world"]
    ex, ey = record["selected_elbow_mm"]
    d = world["pin_span"]
    # The links, shafts, stationary bore and guide sit beneath the final top skin.
    connector("Installed bar from square pin", (0, 0), (ex, ey), 1124, p["steel"])
    connector("Installed bar from round pin", (d, 0), (ex, ey), 1138, p["steel"])
    disc("Covered center joint", (ex, ey, 1125), 26, 35, p["steel"])
    disc("Installed center shaft", (ex, ey, 992), 10, 270, p["steel"])
    guide(world, p, (ex, ey), installed=True)
    side = world["branch"]
    outer, inner = sorted((-side * 160, -side * 410))
    solid("Linkage branch stop", (15, outer, 1108), (520, inner, 1160), p["rail"], 3)

    # The material shell encloses the whole bracket and both branches; drilled bores
    # pass only the outside pin stems. Caps are larger than the bore openings.
    chart = fixed_deck(1209, p)
    cover = solid(
        "Opaque upper linkage cover",
        (-173, -461, 1180),
        (921, 536, 1205),
        p["panel"],
        8,
    )
    for y in (-459, 515):
        solid(
            "Opaque upper side return",
            (-173, y, 698),
            (921, y + 19, 1190),
            p["panel"],
            4,
        )
    for x in (-173, 902):
        solid(
            "Opaque upper side return",
            (x, -441, 698),
            (x + 19, 515, 1190),
            p["panel"],
            4,
        )
    for x in (0, d):
        cut_round(cover, x, 0, 1194, 11, p)
        disc("Exposed threaded outer pin stem", (x, 0, 1170), 9.5, 78, p["steel"])
        disc("Outer shaft seat washer", (x, 0, 1209), 23, 8, p["rail"])
    solid("Square installed head", (-16, -16, 1213), (16, 16, 1217), p["gold"], 1)
    disc("Round installed head", (d, 0, 1215), 17, 4.5, p["cyan"])
    solid("Scribed pin axis", (-83, -1, 1205), (719, 1, 1205.5), p["black"], 0)
    for x, y in ((-84, 205), (856, 205), (-84, -206), (856, -206)):
        bolt("Cover screw", x, y, 1207, p)
    return (
        chart
        | ruler(3, 1205, p)
        | {
            "Square installed head": (0, 0, 1217),
            "Round installed head": (d, 0, 1217.25),
        }
    )


def selector(world: Record, p: Palette) -> dict[str, Vec]:
    cx = 1460
    solid(
        "Selector access casing",
        (cx - 333, -233, 808),
        (cx + 333, 233, 936),
        p["rail"],
        14,
    )
    solid(
        "Internal opaque selector baffle",
        (cx - 227, -143, 936),
        (cx + 227, 143, 944),
        p["black"],
        3,
    )
    for y in (-148, 149):
        solid(
            "Front shutter rim",
            (cx - 248, y - 12, 947),
            (cx + 248, y + 12, 976),
            p["steel"],
            3,
        )
    for x in (cx - 246, cx + 232):
        solid("Front shutter rim", (x, -159, 946), (x + 16, 159, 977), p["steel"], 3)
    solid(
        "Gate divider crossing the pin line",
        (cx - 232, -7, 970),
        (cx + 231, 7, 978),
        p["steel"],
        1,
    )
    y = -world["branch"] * 78
    solid(
        "Closed selector half",
        (cx - 227, y - 67, 946),
        (cx + 227, y + 67, 967),
        p["deck"],
        3,
    )
    solid("Door pull", (cx + 137, y - 13, 967), (cx + 189, y + 13, 983), p["black"], 4)
    bolt("Gate latch fastener", cx + 146, y, 984, p)
    solid(
        "Purple positive-side mark",
        (cx - 272, 171, 936),
        (cx - 232, 192, 939),
        p["purple"],
    )
    solid(
        "Square negative-side mark",
        (cx - 273, -206, 936),
        (cx - 245, -178, 939),
        p["gold"],
    )
    return {
        "Internal opaque selector baffle": (cx, world["branch"] * 78, 944),
        "Closed selector half": (cx, y, 967),
        "Purple positive-side mark": (cx - 252, 181.5, 939),
        "Square negative-side mark": (cx - 259, -192, 939),
    }


def guide(
    world: Record, p: Palette, origin: Point = (0, 0), *, installed: bool = False
) -> dict[str, Vec]:
    ox, oy = origin
    # The rail remains fixed with its pilot base. The shoe and its drop tab are
    # supported by a separate sliding carriage. Their contact face is below the rail.
    z = 844
    if not installed:
        solid(
            "Bench supporting detached guide",
            (-240, -198, 727),
            (418, 182, 781),
            p["deck"],
            6,
        )
    for low, high in ((-75, -63), (-41, -29)):
        solid(
            "Stationary keyed guide rails",
            (ox - 193, oy + low, z),
            (ox + 350, oy + high, z + 24),
            p["rail"],
            1,
        )
    solid(
        "Recessed linear guide floor",
        (ox - 191, oy - 63, z - 48),
        (ox + 348, oy - 41, z - 42),
        p["black"],
        1,
    )
    for lo, hi in (
        (SHOE_HOME - 22, SHOE_HOME - 8),
        (world["far_detent"] + 8, world["far_detent"] + 22),
    ):
        solid(
            "Physical carriage stroke stop",
            (ox + lo, oy - 62, z - 24),
            (ox + hi, oy - 42, z - 1),
            p["rail"],
            1,
        )
    # Surround the pilot with a ring made of four tabs and a real open drilled hole.
    bracket = solid(
        "Stationary bore bracket",
        (ox - 20, oy - 37, z + 1),
        (ox + 93, oy + 22, z + 26),
        p["steel"],
        3,
    )
    cut_round(bracket, ox, oy, z + 15, 13, p)
    collar = disc("Purple stationary bore lining", (ox, oy, z + 27), 16, 3, p["purple"])
    cut_round(collar, ox, oy, z + 27, 11, p)
    y = oy + 103
    solid(
        "Keyed yaw brace off the swept path",
        (ox + 216, y - 15, z + 5),
        (ox + 352, y + 15, z + 24),
        p["steel"],
        2,
    )
    solid(
        "Brass axis arrow shaft",
        (ox + 239, y - 4, z + 24),
        (ox + 289, y + 4, z + 27),
        p["gold"],
        1,
    )
    mesh = bpy.data.meshes.new("Brass arrowhead mesh")
    triangle = (
        (ox + 279, y - 12, z + 27),
        (ox + 313, y, z + 27),
        (ox + 279, y + 12, z + 27),
    )
    mesh.from_pydata([mm(v) for v in triangle], [], [(0, 1, 2)])
    arrow = bpy.data.objects.new("Brass axis arrowhead", mesh)
    bpy.context.collection.objects.link(arrow)
    arrow.data.materials.append(p["gold"])
    stop_marks = {}
    for i, position in enumerate((SHOE_HOME, world["far_detent"]), 1):
        name = f"Keeper detent {i}"
        solid(
            "Detent bridge over moving carrier",
            (ox + position - 7, oy - 70, z + 24),
            (ox + position + 7, oy - 35, z + 26),
            p["rail"],
            0.6,
        )
        disc(name, (ox + position, oy - 53, z + 28), 11, 4, p["ivory"])
        stop_marks[name] = (ox + position, oy - 53, z + 30)
    shown = ox - 67
    y0, y1 = oy + SHOE_Y_OFFSET - SHOE_Y_HALF, oy + SHOE_Y_OFFSET + SHOE_Y_HALF
    solid(
        "Shoe sliding carriage",
        (shown - 8, oy - 62, z - 38),
        (shown + 8, oy - 42, z + 19),
        p["steel"],
        2,
    )
    solid(
        "Shoe downtab",
        (shown - 8, oy - 57, z - 50),
        (shown + 8, y0 + 2, z - 32),
        p["rail"],
        2,
    )
    solid(
        "Moving rectangular witness shoe",
        (shown - SHOE_X_HALF, y0, z - 49),
        (shown + SHOE_X_HALF, y1, z - 32),
        p["shoe"],
        0.6,
    )
    raw = stop_marks | {
        "Purple stationary bore lining": (ox + 15, oy, z + 28.5),
        "Moving rectangular witness shoe": (shown, oy + SHOE_Y_OFFSET, z - 32),
    }
    return raw if installed else raw | ruler(5, 781, p)


def tray(world: Record, p: Palette, installed: bool) -> dict[str, Vec]:
    dx = world["dock_offset"] if installed else 0
    z = 792.35
    marks = {}
    if installed:
        marks |= fixed_deck(819, p)
        for x in (-122, 83, 736, 941):
            solid(
                "Indexed cassette stop block",
                (x - 11, -351, 752),
                (x + 11, -328, 781),
                p["black"],
                2,
            )
        solid(
            "Lower witness bay sliding support",
            (-121, -268, 683),
            (879, 451, 696),
            p["steel"],
            4,
        )
    support = (dx - 117, -263, z - 19), (dx + 675, 452, z)
    solid("Removable witness cassette", *support, p["rail"], 7)
    if installed:
        solid(
            "Opaque removable tray lid",
            (dx - 56, -224, z + 12),
            (dx + 611, 424, z + 28),
            p["deck"],
            5,
        )
        for x in (dx + 184, dx + 423):
            solid(
                "Lid pull grip",
                (x - 49, 67, z + 38),
                (x + 49, 94, z + 57),
                p["black"],
                6,
            )
            for offset in (-34, 34):
                solid(
                    "Lid grip foot",
                    (x + offset - 10, 69, z + 21),
                    (x + offset + 10, 92, z + 39),
                    p["black"],
                    3,
                )
    else:
        solid(
            "Inset flat witness surface", (-63, -222, z), (609, 419, z + 2), p["mat"], 1
        )
    for x, y in TRAY_FRAME:
        solid(
            "Permanent cassette locator pedestal",
            (x + dx - 19, y - 20, z),
            (x + dx + 19, y + 20, z + 28),
            p["rail"],
            2,
        )
    marks |= identify(
        "Cassette datum",
        tuple((x + dx, y) for x, y in TRAY_FRAME),
        z + 28,
        TRAY_COLORS,
        p,
    )
    for option, (x, y) in zip(OPTIONS, world["pucks"], strict=True):
        name = f"Witness puck {option}"
        disc(name, (x + dx, y, z + 2), PUCK_RADIUS, 1.3, p[PUCK_COLOR[option]])
        if not installed:
            marks[name] = (x, y, z + 2.65)
    return marks
