"""Geometry for the railway exhibit, two rail modules, and receiver platform."""

from math import hypot, pi

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.layout import (
    ANCHOR_PAINTS,
    ARM_LOCATORS,
    ARM_PIVOT,
    ARM_ELBOW,
    DRIVE_STOP,
    POST_MARK,
    ARM_TIP,
    ARM_Z,
    CROWN,
    DECK_PITCH,
    DECK_Z,
    FILMS,
    DETENT,
    FLOOR_Z,
    LOCATORS,
    PAD_PAINTS,
    SCALE_TICK,
    SUPPORT_CENTERS,
    SUPPORT_HALF_WIDTH,
    TARGET,
    TRACK_CENTER,
    scale_endpoints,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    CARRIER_RADIUS,
    COMMON_EDGES,
    HOOD,
    PAD_RADIUS,
    POST,
    STALK,
    STOPS,
    WAND_GRID_PITCH,
    Point,
    World,
    curved_return,
    routes,
)

Obj = bpy.types.Object
Mat = bpy.types.Material
XYZ = tuple[float, float, float]
Palette = dict[str, Mat]


def meters(point: XYZ) -> XYZ:
    return tuple(v / 1000 for v in point)


def block(name: str, center: XYZ, sizes: XYZ, mat: Mat) -> Obj:
    return g.block(name, meters(center), meters(sizes), mat)


def puck(name: str, center: XYZ, radius: float, height: float, mat: Mat) -> Obj:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=radius / 1000, depth=height / 1000, location=meters(center)
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def label(name: str, caption: str, position: XYZ, height: int, material: Mat) -> Obj:
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = caption
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = height / 1000
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = meters(position)
    obj.data.materials.append(material)
    return obj


def srgb(sample: int) -> float:
    part = sample / 255
    return part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4


def palette(gray: bool) -> Palette:
    surfaces = {
        "oak": (0.32, 0.215, 0.125),
        "tile": (0.39, 0.34, 0.263),
        "deck": (0.58, 0.505, 0.365),
        "seam": (0.23, 0.20, 0.15),
        "hood": (0.125, 0.278, 0.32),
        "hood_rim": (0.082, 0.183, 0.210),
        "gunmetal": (0.158, 0.169, 0.172),
        "brass": (0.47, 0.31, 0.14),
        "silver": (0.53, 0.53, 0.45),
        "body": (0.41, 0.48, 0.50),
        "rope": (0.28, 0.055, 0.062),
        "paper": (0.63, 0.47, 0.28),
        "ink": (0.018, 0.025, 0.031),
        "ruler": (0.74, 0.68, 0.56),
        "furniture": (0.28, 0.18, 0.105),
    }
    result = {}
    for name, rgb in surfaces.items():
        tone = tuple(rgb)
        if gray:
            mean = sum(tone) / 3
            tone = tuple((v + mean * 2) / 3 for v in tone)
        result[name] = g.material(name, tone, shader="diffuse")

    swatches = {
        "crown": CROWN,
        "target": TARGET,
        "detent": DETENT,
        "track": TRACK_CENTER,
        "arm_pivot": ARM_PIVOT,
        "arm_tip": ARM_TIP,
        "arm_elbow": ARM_ELBOW,
        "drive_stop": DRIVE_STOP,
        "post_mark": POST_MARK,
        "scale_tick": SCALE_TICK,
        **{f"locator{i}": color for i, color in enumerate(ANCHOR_PAINTS)},
        **{
            f"pad{letter}": color
            for letter, color in zip("ABCD", PAD_PAINTS, strict=True)
        },
    }
    for name, rgb in swatches.items():
        result[name] = g.material(name, tuple(map(srgb, rgb)))
    return result


def gallery(m: Palette, *, detailed: bool, clutter: bool) -> None:
    block("Gallery stone floor", (1470, 0, -50), (11000, 7400, 100), m["tile"])
    for x in range(-3900, 7000, 650):
        block("Stone grout", (x, 0, 1.5), (3, 7300, 1), m["seam"])
    for y in range(-3300, 3400, 650):
        block("Stone grout", (1510, y, 2.0), (10500, 3, 1), m["seam"])
    if not detailed:
        return

    block("Exhibit room back wall", (1470, 2910, 1450), (10550, 110, 2900), m["tile"])
    block("Museum skirting", (1470, 2848, 82), (10490, 24, 164), m["oak"])
    if not clutter:
        return

    for x, y in ((-775, -1290), (900, -1450), (2720, -1450), (3890, -1300)):
        puck("Visitor rope base", (x, y, 19), 91, 36, m["gunmetal"])
        puck("Visitor rope post", (x, y, 264), 16, 490, m["brass"])
        puck("Visitor rope cap", (x, y, 513), 24, 26, m["silver"])
    block("Visitor rope", (1810, -1450, 460), (1820, 19, 21), m["rope"])
    block("Bench seat", (835, 1450, 413), (880, 260, 62), m["furniture"])
    for x in (495, 1175):
        block("Bench leg", (x, 1450, 189), (78, 220, 380), m["oak"])
    block("Exhibit literature stand", (3290, 1460, 402), (485, 255, 840), m["oak"])
    block("Exhibit literature", (3280, 1460, 827), (281, 142, 21), m["paper"])


def grid(
    role: str,
    x_lower: int,
    x_upper: int,
    y_lower: int,
    y_upper: int,
    pitch: int,
    z: int,
    mat: Mat,
) -> None:
    for x in range(x_lower, x_upper + 1, pitch):
        block(
            f"{role} longitudinal grout",
            (x, (y_lower + y_upper) / 2, z),
            (2, y_upper - y_lower, 1),
            mat,
        )
    for y in range(y_lower, y_upper + 1, pitch):
        block(
            f"{role} transverse grout",
            ((x_lower + x_upper) / 2, y, z + 1),
            (x_upper - x_lower, 2, 1),
            mat,
        )


def locator(center: Point, top: int, i: int, m: Palette) -> None:
    x, y = center
    puck(f"Frame bolt {i} brass collar", (x, y, top + 4), 34, 6, m["brass"])
    puck(f"Frame bolt {i} center", (x, y, top + 8), 23, 4, m[f"locator{i}"])


def metric_ruler(role: int, m: Palette) -> None:
    first, second = scale_endpoints(role)
    x, y, z = first
    pitch = second[0] - x
    middle = x + pitch / 2
    block("Metric ruler face", (middle, y, z - 1.5), (pitch + 87, 79, 2), m["ruler"])
    block("Metric ruler baseline", (middle, y, z + 0.05), (pitch, 4, 1), m["ink"])
    for i, point in enumerate((first, second)):
        block(f"Metric ruler tick {i}", point, (7, 22, 2), m["scale_tick"])

    turn = FILMS[role].sign
    text = label(
        "Metric ruler pitch",
        f"{pitch:g} mm",
        (middle, y + 27 * turn, z + 2),
        42,
        m["ink"],
    )
    if turn < 0:
        text.rotation_euler.z = pi


def frame_datum(z: int, m: Palette) -> None:
    """Duplicate one handed frame mark on both removable levels."""
    x, y = LOCATORS[0]
    horizontal = (x + 170, y - 34, z + 4)
    vertical = (x - 32, y + 40, z + 4)
    block("Frame datum long enamel run", horizontal, (372, 21, 2), m["ink"])
    block("Frame datum short enamel return", vertical, (21, 165, 2), m["ink"])
    label("Frame datum plate", "DATUM", (x + 184, y - 68, z + 6), 48, m["ink"])


def frame(m: Palette, *, role: int, world: World) -> None:
    block("Oak exhibit base", (1540, 0, FLOOR_Z - 95), (4070, 2020, 150), m["oak"])
    block(
        "Lower pad survey table", (1540, 0, FLOOR_Z - 24), (4020, 2000, 48), m["deck"]
    )
    for i, (x, y) in enumerate(SUPPORT_CENTERS):
        block(
            f"Rail frame support {i}",
            (x, y, (DECK_Z + 78) / 2),
            (2 * SUPPORT_HALF_WIDTH, 2 * SUPPORT_HALF_WIDTH, DECK_Z - 78),
            m["gunmetal"],
        )
    for x_stop, bracket_x in ((-620, -501), (3670, 3532)):
        width = abs(x_stop - bracket_x) + 126
        for y in (-965, 965):
            for z in (FLOOR_Z - 105, DECK_Z - 63):
                block(
                    "Steel frame cleat",
                    ((x_stop + bracket_x) / 2, y, z),
                    (width, 348, 57),
                    m["gunmetal"],
                )
    if role == 7:
        grid("Pad deck", -400, 3400, -900, 900, DECK_PITCH, FLOOR_Z + 2, m["seam"])
        metric_ruler(role, m)
        frame_datum(FLOOR_Z, m)
        for i, center in enumerate(LOCATORS):
            locator(center, FLOOR_Z + 3, i, m)
        x, y = POST
        puck("Fixed sweep post base", (x, y, FLOOR_Z + 6), 42, 12, m["brass"])
        puck("Fixed sweep post upright", (x, y, FLOOR_Z + 49), 28, 86, m["gunmetal"])
        puck(
            "Fixed sweep post foot survey ring",
            (x, y, FLOOR_Z + 13),
            36,
            3,
            m["post_mark"],
        )
        puck("Fixed sweep post top", (x, y, FLOOR_Z + 92), 28, 1, m["brass"])
        puck("Fixed sweep post center", (x, y, FLOOR_Z + 93), 23, 2, m["post_mark"])
        label("Fixed post ID", "POST", (x - 78, y - 51, FLOOR_Z + 8), 27, m["ink"])
        for letter, (x, y) in zip("ABCD", world.pads, strict=True):
            puck(
                f"Pad {letter} switch",
                (x, y, FLOOR_Z + 9),
                PAD_RADIUS + 12,
                15,
                m["gunmetal"],
            )
            puck(
                f"Pad {letter} center",
                (x, y, FLOOR_Z + 20),
                PAD_RADIUS,
                7,
                m[f"pad{letter}"],
            )
            text = label(
                f"Pad {letter} letter",
                letter,
                (x - 85, y + 2, FLOOR_Z + 10),
                73,
                m["ink"],
            )
            if FILMS[role].sign < 0:
                text.rotation_euler.z = pi
        return

    for letter, (x, y) in zip("ABCD", world.pads, strict=True):
        obj = puck(
            f"Covered pad {letter}",
            (x, y, FLOOR_Z + 11),
            PAD_RADIUS,
            20,
            m[f"pad{letter}"],
        )
        only_direct_rays(obj)
    block("Oak deck apron", (1540, 0, DECK_Z - 49), (4100, 2050, 94), m["oak"])
    block(
        "Removable blue-hood deck", (1540, 0, DECK_Z - 10), (4020, 2000, 20), m["deck"]
    )
    grid("Rail deck", -400, 3400, -900, 900, DECK_PITCH, DECK_Z + 2, m["seam"])
    metric_ruler(role, m)
    frame_datum(DECK_Z, m)
    for i, center in enumerate(LOCATORS):
        locator(center, DECK_Z + 3, i, m)


def strip(
    name: str, path: tuple[Point, ...], offset: float, width: float, z: float, mat: Mat
) -> Obj:
    vertices = []
    for i, (x, y) in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        length = hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        for lateral in (offset - width / 2, offset + width / 2):
            vertices.append(meters((x + lateral * nx, y + lateral * ny, z)))
    faces = [(i, i + 1, i + 3, i + 2) for i in range(0, len(vertices) - 2, 2)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, (), faces)
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    modifier = obj.modifiers.new("Track thickness", "SOLIDIFY")
    modifier.thickness = 0.004
    return obj


def only_direct_rays(obj: Obj) -> None:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def track_piece(
    name: str, path: tuple[Point, ...], m: Palette, *, under_closed_cover: bool = False
) -> None:
    pieces = [strip(f"{name}·guide floor", path, 0, 88, DECK_Z + 11, m["track"])]
    for side in (-1, 1):
        pieces.append(
            strip(f"{name}·rail {side}", path, side * 51, 16, DECK_Z + 22, m["silver"])
        )
    if under_closed_cover:
        for obj in pieces:
            only_direct_rays(obj)


def track(world: World, m: Palette, *, closed: bool) -> None:
    model = routes(world.connector)
    for a, b in COMMON_EDGES:
        track_piece(f"Exterior segment {a}-{b}", model[a, b], m)
    for stop, end in ((1, 1040), (5, 1040), (2, 1980), (6, 1980)):
        x, y = STOPS[stop]
        track_piece(f"Fixed portal rail {stop}", ((x, y), (end, y)), m)
    if world.connector == "through":
        for y in (-450, 450):
            track_piece(
                f"Interior through rail {y}",
                ((1040, y), (1980, y)),
                m,
                under_closed_cover=closed,
            )
    else:
        for entrance, bow in ((1040, 1210), (1980, 1810)):
            track_piece(
                f"Interior U rail {entrance}",
                curved_return((entrance, -450), (entrance, 450), bow),
                m,
                under_closed_cover=closed,
            )
    for i, (x, y) in enumerate(STOPS):
        puck(f"Detent {i} seat", (x, y, DECK_Z + 19), 34, 14, m["silver"])
        puck(f"Detent {i} center", (x, y, DECK_Z + 29), 22, 8, m["detent"])


def hood(m: Palette) -> None:
    x1, y1, x2, y2 = HOOD
    xc = (x1 + x2) / 2
    block("Opaque blue bridge cover", (xc, 0, 1422), (x2 - x1, y2 - y1, 66), m["hood"])
    for y in (y1 + 10, y2 - 10):
        block(
            "Bridge hood long side", (xc, y, 1245.5), (x2 - x1, 20, 287), m["hood_rim"]
        )
    for x in (x1 + 10, x2 - 10):
        for y, width in ((0, 638), (-620, 50), (620, 50)):
            block("Bridge portal jamb", (x, y, 1245.5), (20, width, 287), m["hood_rim"])
    for x in (x1 + 45, x2 - 45):
        for y in (y1 + 45, y2 - 45):
            puck("Hood mounting screw", (x, y, 1458), 13, 7, m["silver"])
    block("Museum bridge grille frame", (xc, -40, 1458), (274, 78, 8), m["gunmetal"])
    for x in range(int(xc) - 120, int(xc) + 127, 21):
        block("Museum bridge grille", (x, -40, 1464), (5, 64, 9), m["silver"])


def carrier(stop: int, marked: bool, m: Palette) -> None:
    x, y = STOPS[stop]
    puck(
        f"Carrier {stop} undercarriage",
        (x, y, 1151),
        CARRIER_RADIUS - 12,
        41,
        m["gunmetal"],
    )
    puck(f"Carrier {stop} body", (x, y, 1207), CARRIER_RADIUS, 89, m["body"])
    puck(
        f"Carrier {stop} brushed rim", (x, y, 1251), CARRIER_RADIUS - 5, 13, m["silver"]
    )
    puck(f"Carrier {stop} top", (x, y, 1258), CARRIER_RADIUS - 17, 12, m["body"])
    if marked:
        puck(f"Carrier {stop} orange removal band", (x, y, 1266), 69, 6, m["target"])
    puck(f"Carrier {stop} crown", (x, y, 1273), 27, 12, m["crown"])


def gauge(world: World, m: Palette) -> None:
    block("Spare arm transfer bench", (285, 0, ARM_Z - 150), (1165, 780, 270), m["oak"])
    block("Spare arm measurement jig", (290, 0, ARM_Z - 16), (1100, 720, 34), m["deck"])
    grid("Arm jig", -200, 800, -300, 300, WAND_GRID_PITCH, ARM_Z + 4, m["seam"])
    for i, center in enumerate(ARM_LOCATORS):
        locator(center, ARM_Z + 6, i, m)
    block(
        "Arm telescoping guide",
        (world.arm_radius / 2, 0, ARM_Z + 30),
        (world.arm_radius + 46, 44, 46),
        m["gunmetal"],
    )
    block(
        "Arm visible slide",
        (world.arm_radius / 2, 0, ARM_Z + 56),
        (world.arm_radius, 25, 10),
        m["silver"],
    )
    puck("Arm black pivot bushing", (0, 0, ARM_Z + 31), 53, 64, m["gunmetal"])
    puck("Arm pivot center", (0, 0, ARM_Z + 68), 21, 8, m["arm_pivot"])
    puck("Arm tip support", (world.arm_radius, 0, ARM_Z + 55), 26, 28, m["brass"])
    puck("Arm tip center", (world.arm_radius, 0, ARM_Z + 68), 15, 8, m["arm_tip"])
    block(
        "Non-retracting inner stalk jacket",
        (STALK / 2, 0, ARM_Z + 46),
        (STALK, 40, 15),
        m["gunmetal"],
    )
    puck("Rigid stalk end index", (STALK, 0, ARM_Z + 68), 15, 8, m["arm_elbow"])
    sy = 1 if world.clockwise else -1
    for side in (-1, 1):
        puck(
            "Keyed alternate stop socket",
            (57, side * 92, ARM_Z + 15),
            31,
            20,
            m["gunmetal"],
        )
    block("Fixed blocking flank", (57, sy * 92, ARM_Z + 46), (42, 52, 58), m["brass"])
    puck("Fitted stop index", (57, sy * 92, ARM_Z + 78), 17, 8, m["drive_stop"])
    label("Home axis mark", "PARKED HOME +X", (295, 111, ARM_Z + 8), 27, m["ink"])
    label(
        "Jacket callout",
        "SOLID STALK TO GREEN INDEX",
        (325, -106, ARM_Z + 7),
        22,
        m["ink"],
    )
    label(
        "Turn stop callout",
        "TURN AWAY FROM FITTED STOP",
        (255, 254, ARM_Z + 7),
        22,
        m["ink"],
    )
    label(
        "Height datum",
        "STALK ABOVE PAD 35 mm / POST TOP ABOVE PAD 92 mm",
        (392, -271, ARM_Z + 7),
        16,
        m["ink"],
    )
    metric_ruler(6, m)


def assemble(role: int, world: World, m: Palette) -> None:
    if role == 6:
        gauge(world, m)
        return
    frame(m, role=role, world=world)
    if role == 7:
        return
    track(world, m, closed=role != 2)
    if role == 2:
        return
    hood(m)
    state = world.occupancies[0 if role == 1 else role - 2]
    for stop in sorted(state):
        carrier(stop, marked=role == 1 and stop == state[0], m=m)
