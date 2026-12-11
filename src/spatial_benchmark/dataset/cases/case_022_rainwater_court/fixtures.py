"""Physical garden compartments, tank shells, plumbing and survey surfaces."""

from math import cos, pi, sin

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    COLLAR_X,
    COLLARS,
    CROSS_GAUGE_X,
    MEASURE_Y,
    MOUTH_GAUGE_X,
    PALETTE,
    PIPE_RADIUS,
    RIM_RADIUS,
    RECEIVER_VENT,
    ROOMS,
    SOURCE_GAUGE_X,
    SOURCE_VENT,
    STAGES,
    SUPPLY_X,
    WATER_X,
    World,
    film,
    receiver_port,
    source_port,
    waypoints,
)

Object = bpy.types.Object
Material = bpy.types.Material


def linear(rgb: str) -> tuple[float, float, float]:
    values = [int(rgb[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in values
    )


def materials() -> dict[str, Material]:
    matte = {
        "brick": "8c8068",
        "mortar": "aaa183",
        "floor": "82796b",
        "trim": "786c58",
        "support": "96a09a",
        "tank_a": "708d85",
        "tank_b": "777e92",
        "source_tank": "79908a",
        "steel": "596773",
        "pipe": "354047",
        "cap": "605f58",
        "brass": "9a835b",
        "plate": "d3c3a4",
        "soil": "403d2c",
        "stem": "4a652d",
        "leaf": "748850",
        "pot": "9c6747",
        "box": "8f886e",
        "ink": "222b27",
        "black": "171a17",
        "paper": "ded7be",
        "empty_tube": "c7d7d0",
    }
    result = {
        name: g.material(name, linear(rgb), shader="diffuse")
        for name, rgb in matte.items()
    }
    # Paint-marker materials have no light sampling, so they preserve their survey color.
    result.update(
        {
            name: g.material(f"Survey paint {name}", linear(rgb))
            for name, rgb in PALETTE.items()
        }
    )
    window = bpy.data.materials.new("Clear sight column front")
    window.use_nodes = True
    tree = window.node_tree
    tree.nodes.clear()
    transparent = tree.nodes.new("ShaderNodeBsdfTransparent")
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(transparent.outputs[0], output.inputs[0])
    result["window"] = window
    return result


def text(name: str, value: str, at: Point, scale: float, mat: Material) -> Object:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = value
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = scale
    curve.materials.append(mat)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = at
    obj.rotation_euler.x = pi / 2
    return obj


def sign(
    name: str,
    x: float,
    y: float,
    z: float,
    width: float,
    value: str,
    m: dict[str, Material],
) -> None:
    cube(name, (x, y, z), (width, 0.023, 0.12), m["plate"], 0.008)
    text(f"{name} type", value, (x, y - 0.013, z), 0.075, m["ink"])


def axial(
    name: str, xyz: Point, radius: float, length: float, material: Material
) -> Object:
    obj = cylinder(name, xyz, radius, length, material)
    obj.rotation_euler.x = pi / 2
    return obj


def hollow(
    name: str,
    spine: list[Point],
    outer: float,
    inner: float,
    m: Material,
    stripe: Material | None = None,
    spans: list[tuple[int, int]] | None = None,
) -> Object:
    """One watertight annular shell with an open circular lumen at both ends."""
    ring_n = 16
    vertices = []
    faces = []
    color_faces = []
    vectors = list(map(Vector, spine))
    for i, p in enumerate(vectors):
        tangent = (
            vectors[min(i + 1, len(spine) - 1)] - vectors[max(i - 1, 0)]
        ).normalized()
        front = Vector((0, -1, 0))
        front = front - tangent * front.dot(tangent)
        if front.length < 1e-4:
            front = Vector((0, 1, 0)).cross(Vector((1, 0, 0)))
        front.normalize()
        up = tangent.cross(front).normalized()
        for radius in (outer, inner):
            for j in range(ring_n):
                angle = 2 * pi * j / ring_n
                vertices.append(
                    tuple(p + radius * (front * cos(angle) + up * sin(angle)))
                )

    def index(i: int, layer: int, j: int) -> int:
        return (i * 2 + layer) * ring_n + j % ring_n

    for i in range(len(spine) - 1):
        highlighted = any(left <= i < right - 1 for left, right in spans or ())
        for layer in (0, 1):
            for j in range(ring_n):
                face = (
                    index(i, layer, j),
                    index(i, layer, j + 1),
                    index(i + 1, layer, j + 1),
                    index(i + 1, layer, j),
                )
                if highlighted and layer == 0 and j in (0, ring_n - 1):
                    color_faces.append(len(faces))
                faces.append(face if layer == 0 else face[::-1])
    for i in (0, len(spine) - 1):
        for j in range(ring_n):
            face = (
                index(i, 0, j),
                index(i, 1, j),
                index(i, 1, j + 1),
                index(i, 0, j + 1),
            )
            faces.append(face if i == 0 else face[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(m)
    if stripe:
        obj.data.materials.append(stripe)
        for i in color_faces:
            mesh.polygons[i].material_index = 1
    return obj


def bore(face: Object, points: list[tuple[Point, float]], m: Material) -> None:
    for position, radius in points:
        bit = axial("Drill spindle", position, radius, 0.20, m)
        modifier = face.modifiers.new("Actual circular aperture", "BOOLEAN")
        modifier.operation = "DIFFERENCE"
        modifier.object = bit
        bpy.context.view_layer.objects.active = face
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(bit, do_unlink=True)


def sill(
    name: str, x: float, z: float, width: float, paint: str, m: dict[str, Material]
) -> Point:
    cube(f"{name} ledger", (x, -0.36, z), (width, 0.15, 0.115), m["support"], 0.008)
    cube(name, (x, MEASURE_Y, z), (width - 0.1, 0.007, 0.022), m[paint], 0)
    return x, MEASURE_Y - 0.004, z


def ruler(x: float, z: float, m: dict[str, Material]) -> list[Point]:
    cube(
        "Folding vertical survey rule",
        (x, MEASURE_Y + 0.016, z + 0.5),
        (0.099, 0.029, 1.145),
        m["paper"],
        0.006,
    )
    for i in range(11):
        width = 0.076 if i in (0, 5, 10) else 0.048
        cube(
            "Ruler ticks",
            (x - 0.010, MEASURE_Y - 0.001, z + i * 0.1),
            (width, 0.004, 0.007),
            m["ink"],
            0,
        )
    for v in (0, 1):
        cube(
            "One metre witness tick",
            (x, MEASURE_Y - 0.005, z + v),
            (0.078, 0.004, 0.022),
            m["gauge"],
            0,
        )
    text(
        "Survey metre label",
        "1 m",
        (x + 0.134, MEASURE_Y - 0.009, z + 0.5),
        0.062,
        m["ink"],
    )
    return [(x, MEASURE_Y - 0.008, z), (x, MEASURE_Y - 0.008, z + 1)]


def plant(name: str, x: float, z: float, m: dict[str, Material]) -> None:
    pot = cylinder(name, (x, -0.48, z + 0.123), 0.102, 0.245, m["pot"])
    pot.modifiers.new("Pot bevel", "BEVEL").width = 0.008
    cylinder("Pot soil", (x, -0.48, z + 0.246), 0.093, 0.010, m["soil"])
    for i in range(8):
        a = i * 2 * pi / 8
        for h in (0.29, 0.37):
            stem = Vector((x, -0.48, z + 0.24))
            tip = Vector(
                (x + 0.124 * cos(a), -0.48 + 0.14 * sin(a), z + h + 0.08 * (i % 3))
            )
            d = tip - stem
            bark = cylinder("Stem", tuple((tip + stem) / 2), 0.006, d.length, m["stem"])
            bark.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=10, ring_count=6, location=tuple(tip)
            )
            leaf = bpy.context.object
            leaf.name = "Garden bay foliage"
            leaf.scale = (0.063, 0.020, 0.029)
            leaf.rotation_euler.z = a
            leaf.data.materials.append(m["leaf"])


def masonry(name: str, pieces: list[tuple[Point, Point]], material: Material) -> None:
    """Combine the fixed shallow wall blocks into one Blender mesh."""
    edges = (
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
    )
    vertices = []
    faces = []
    for center, dims in pieces:
        index = len(vertices)
        vertices.extend(
            tuple(
                a + sign * b / 2
                for a, b, sign in zip(center, dims, (i, j, k), strict=True)
            )
            for i in (-1, 1)
            for j in (-1, 1)
            for k in (-1, 1)
        )
        faces.extend(tuple(index + corner for corner in face) for face in edges)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    wall = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(wall)
    wall.data.materials.append(material)


def gallery(
    role: int, world: World, dressed: bool, clutter: bool, m: dict[str, Material]
) -> None:
    x, _, z = film(role, world)
    base = (
        world.upper / 1000,
        world.upper / 1000 - 0.75,
        0.59,
        0.7,
        world.lower / 1000 - 0.6,
        world.lower / 1000,
        world.lower / 1000,
    )[role - 1]
    width = 4.9 if role <= 4 else 5.8
    panel_width = width + 0.2
    cube(
        "Continuous garden bay masonry backing",
        (x, 2.63, z),
        (panel_width, 0.18, 5.2),
        m["mortar"],
        0.02,
    )
    if dressed:
        pieces = []
        for i in range(13):
            brick_z = z - 2.42 + i * 0.38
            for j in range(-3, 4):
                bx = x + j * 0.89 + (0.445 if i % 2 else 0)
                if abs(bx - x) <= width / 2 + 0.35:
                    pieces.append(((bx, 2.53, brick_z), (0.877, 0.021, 0.367)))
        masonry(
            "Shallow fitted stone courses",
            pieces,
            m[("brick", "brick", "steel", "trim", "brick", "brick", "brick")[role - 1]],
        )
    for dx in (-width / 2, width / 2):
        cube(
            "Masonry room return",
            (x + dx, -0.80, z),
            (0.18, 0.48, 5.15),
            m["mortar"],
            0.012,
        )
    cube(
        "Bay paving",
        (x, -0.51, base - (0.058 if role in (1, 6, 7) else 0.033)),
        (width + 0.19, 2.05, 0.066),
        m["floor"],
        0.008,
    )
    if role == 1:
        cube(
            "Source chase end pier",
            (x + 1.72, -0.58, base + 1.15),
            (0.40, 0.18, 2.79),
            m["mortar"],
            0.012,
        )
    if role >= 6:
        for side in (-1, 1):
            cube(
                "Receiver masonry chase door",
                (x + side * 2.30, -0.57, z),
                (0.95, 0.14, 4.07),
                m["mortar"],
                0.015,
            )
            cube(
                "Recessed service skirt",
                (x + side * 1.61, -0.42, base + 0.17),
                (0.36, 0.027, 0.51),
                m["support"],
                0.007,
            )
    if role in (2, 3, 4):
        for side in (-1, 1):
            cover_x = x + side * 1.49
            cube(
                "Opaque conduit return",
                (cover_x, -0.505, z),
                (0.83, 0.08, 1.45),
                m["support"],
                0.019,
            )
            cube(
                "Dark return trim",
                (x + side * 1.083, -0.555, z),
                (0.055, 0.055, 1.46),
                m["trim"],
                0.006,
            )
        cube(
            "Service wall backing plate",
            (x, 0.100, z),
            (2.36, 0.08, 1.30),
            m["support"],
            0.022,
        )
    if dressed and role in (2, 3, 4):
        length = 2.25 if role != 3 else 2.68
        support = (0.65, 0.61, 0.70)[role - 2]
        material = m[("trim", "steel", "support")[role - 2]]
        cube(
            "Local service shelter header",
            (x, 0.03, z + support),
            (length, 0.21, 0.106),
            material,
            0.009,
        )
        if role == 3:
            for side in (-1, 1):
                cube(
                    "Steel underpath lintel suspension",
                    (x + 1.04 * side, 0.02, z + 0.96),
                    (0.084, 0.15, 0.64),
                    material,
                    0.006,
                )
    if clutter:
        plants = {1: -1.66, 2: 1.63, 3: 1.60, 4: -1.62, 5: 1.88, 6: 2.04, 7: 2.04}
        plant("Terracotta planter", x + plants[role], base, m)
        if role in (2, 3, 4, 6, 7):
            cube(
                "Folded garden equipment case",
                (x + 0.73, -0.19, base + 0.095),
                (0.39, 0.18, 0.16),
                m["box"],
                0.020,
            )
        if role in (1, 2, 3, 4):
            sign(
                "Area crossplate",
                x,
                -0.01,
                z + (0.98 if role > 1 else 1.08),
                1.25,
                ("UPPER COURT", "SEEDLING WALL", "PATH OVERPASS", "VALVE SHED")[
                    role - 1
                ],
                m,
            )


def tank_shell(
    name: str,
    x: float,
    z: float,
    height: float,
    width: float,
    paint: str,
    drain: Point,
    m: dict[str, Material],
) -> Object:
    body = m[paint]
    for side in (-1, 1):
        cube(
            f"{name} outer side",
            (x + side * width / 2, 0.029, z + height / 2),
            (0.052, 0.82, height),
            body,
            0.015,
        )
    cube(f"{name} base", (x, 0.004, z + 0.035), (width, 0.829, 0.07), body, 0.015)
    rear = cube(
        f"{name} rear panel",
        (x, 0.422, z + height / 2),
        (width, 0.050, height),
        body,
        0,
    )
    bore(rear, [((drain[0], 0.422, drain[2]), PIPE_RADIUS + 0.0007)], body)
    roof = cube(
        f"{name} roof left",
        (x - 0.113, 0.028, z + height),
        (width - 0.226, 0.82, 0.051),
        body,
        0.008,
    )
    cube(
        f"{name} roof right surround",
        (x + width / 2 - 0.077, 0.028, z + height),
        (0.154, 0.82, 0.05),
        body,
        0.008,
    )
    for y in (-0.27, 0.20):
        cube(
            f"{name} vent mount",
            (x + width / 2 - 0.180, y, z + height),
            (0.081, 0.326, 0.045),
            body,
            0.004,
        )
    return roof


def vent(
    name: str, x: float, z: float, high_mm: int, width: float, m: dict[str, Material]
) -> None:
    p = x + width / 2 - 0.176
    height = z + high_mm / 1000
    hollow(
        f"{name} open atmospheric vent",
        [
            (p, 0.018, height - 0.205),
            (p, 0.018, height - 0.025),
            (p, 0.000, height),
            (p, -0.09, height),
            (p, -0.18, height),
        ],
        0.028,
        0.017,
        m["steel"],
    )


def chamber_water(
    name: str, x: float, z: float, surface: float, width: float, m: dict[str, Material]
) -> Object:
    bottom = z + 0.073
    return cube(
        name,
        (x, 0.044, (surface + bottom) / 2),
        (width - 0.109, 0.662, surface - bottom),
        m["water"],
        0,
    )


def source_tanks(world: World, m: dict[str, Material]) -> tuple[list[Object], Record]:
    z = world.upper / 1000
    liquids = []
    lines = {}
    for i, name in enumerate(STAGES[0][0]):
        x = SUPPLY_X[i]
        width = 1.19
        top = 2.03
        drain = source_port(i, world)
        tank_shell(name, x, z, top, width, "source_tank", drain, m)
        front = cube(
            f"{name} opaque front",
            (x, -0.365, z + top / 2),
            (width, 0.054, top),
            m["source_tank"],
            0,
        )
        bore(
            front,
            [((WATER_X[i], -0.365, z + local), 0.0225) for local in (0.169, 1.97)],
            m["source_tank"],
        )
        vent(name, x, z, SOURCE_VENT, width, m)
        liquid_z = z + world.water[i] / 1000
        liquids.append(chamber_water(f"{name} rainwater", x, z, liquid_z, width, m))
        tx = WATER_X[i]
        cube(
            f"{name} sight-tube backing",
            (tx, -0.41, z + 1.075),
            (0.203, 0.032, 1.84),
            m["empty_tube"],
            0.009,
        )
        # The fluid sight strip is optically clear from the front. Its connecting
        # lower and upper nipples meet the source tank at the same elevations.
        for elevation in (z + 0.169, z + 1.97):
            hollow(
                f"{name} open gauge tap",
                [(tx, -0.466, elevation), (tx, -0.327, elevation)],
                0.022,
                0.013,
                m["steel"],
            )
        for dx in (-0.10, 0.10):
            cube(
                f"{name} sight-tube lip",
                (tx + dx, -0.461, z + 1.075),
                (0.020, 0.060, 1.86),
                m["steel"],
                0.004,
            )
        bottom = z + 0.17
        water = cube(
            f"{name} visible sight tube water",
            (tx, -0.441, (liquid_z + bottom) / 2),
            (0.172, 0.042, liquid_z - bottom),
            m["water"],
            0,
        )
        liquids.append(water)
        cube(
            f"{name} clear sight tube front",
            (tx, -0.485, z + 1.075),
            (0.174, 0.009, 1.834),
            m["window"],
            0.002,
        )
        lines[name] = (tx, -0.462, liquid_z)
        axial(
            f"{name} source collar identifier",
            (x - 0.123, -0.405, z + 0.253),
            0.052,
            0.025,
            m[name],
        )
        text(
            f"{name} source plate type",
            name.upper(),
            (x - 0.075, -0.399, z + 0.403),
            0.066,
            m["ink"],
        )
    return liquids, {
        "waterlines": lines,
        "datum": sill("Upper source sill", 0, z, 3.18, "upper", m),
        "gauge": ruler(SOURCE_GAUGE_X, z + 0.12, m),
    }


def receiver_tank(
    world: World, receiver: int, m: dict[str, Material]
) -> tuple[list[Object], list[Object], Record]:
    name = ("potting", "arbor")[receiver]
    x = ROOMS[6 if receiver == 0 else 5]
    z = world.lower / 1000
    height = 3.02
    width = 2.86
    paint = "tank_a" if name == "arbor" else "tank_b"
    tank_shell(name, x, z, height, width, paint, receiver_port(receiver, world), m)
    vent(name, x, z, RECEIVER_VENT, width, m)
    positions = [
        (x + dx, -0.372, z + world.rims["ABCD".index(letter)] / 1000 - RIM_RADIUS)
        for dx, letter in zip(COLLAR_X, COLLARS[name], strict=True)
    ]
    face = cube(
        f"{name} opaque front plate",
        (x, -0.36, z + height / 2),
        (width, 0.058, height),
        m[paint],
        0,
    )
    bore(face, [(at, RIM_RADIUS) for at in positions], m[paint])
    caps = []
    openings = {}
    for at, letter in zip(positions, COLLARS[name], strict=True):
        a, y, h = at
        hollow(
            f"Mouth {letter} inner wall",
            [(a, y - 0.109, h), (a, y + 0.045, h)],
            RIM_RADIUS + 0.031,
            RIM_RADIUS,
            m["brass"],
        )
        axial(
            f"Mouth {letter} dark interior",
            (a, 0.386, h),
            RIM_RADIUS + 0.014,
            0.004,
            m["opening"],
        )
        caps.append(
            axial(
                f"Mouth {letter} operating cover",
                (a, y - 0.116, h),
                RIM_RADIUS + 0.033,
                0.013,
                m["cap"],
            )
        )
        sign(
            f"Mouth {letter} service plaque",
            a,
            -0.397,
            h + RIM_RADIUS + 0.14,
            0.18,
            letter,
            m,
        )
        openings[letter] = (a, y - 0.113, h + RIM_RADIUS)
    sign(
        f"{name} receiver plate",
        x,
        -0.395,
        z + height + 0.135,
        1.08,
        f"{name.upper()} TANK",
        m,
    )
    liquids = [
        chamber_water(
            f"{name} as-filled rainwater",
            x,
            z,
            z + world.surface(receiver) / 1000,
            width,
            m,
        )
    ]
    return (
        liquids,
        caps,
        {
            "mouth_rims": openings,
            "gauge": ruler(x + MOUTH_GAUGE_X, z + 0.20, m),
            "datum": sill(f"{name} receiver sill", x, z, 3.42, "lower", m),
        },
    )


def fixture_tags(stage: int, world: World, m: dict[str, Material]) -> Record:
    marks = {}
    for label, p in waypoints(world, stage).items():
        x, y, z = p
        axial(f"{label} pipe tag bracket", (x, y - 0.044, z), 0.043, 0.047, m["steel"])
        axial(
            f"{label} physical colored pipe tag",
            (x, y - 0.065, z),
            0.043,
            0.015,
            m[label],
        )
        text(
            f"{label} terminal label",
            label.upper(),
            (x, -0.44, z + 0.094),
            0.061,
            m["ink"],
        )
        marks[label] = (x, y - 0.074, z)
    return marks


def common_terrace(world: World, m: dict[str, Material]) -> Record:
    x = ROOMS[4]
    low = world.lower / 1000
    high = world.upper / 1000
    cube(
        "Continuous opaque terrace facade",
        (x, -0.23, low + 1.45),
        (5.85, 0.16, 3.85),
        m["brick"],
        0.013,
    )
    cube(
        "Lower ledge retaining wall",
        (x - 1.64, -0.12, low - 0.35),
        (1.65, 0.53, 0.70),
        m["brick"],
        0.021,
    )
    cube(
        "Upper banking retaining wall",
        (x + 1.54, -0.12, high - 0.58),
        (1.76, 0.53, 1.16),
        m["brick"],
        0.021,
    )
    for i in range(8):
        h = low + (high - low) * i / 8
        t = x - 0.911 + i * 0.252
        cube(
            "Solid terrace step",
            (t, -0.225, (h + low - 0.66) / 2),
            (0.262, 0.31, h - low + 0.66),
            m["brick"],
            0.008,
        )
        cube(
            "Pale terrace tread",
            (t, -0.352, h),
            (0.264, 0.080, 0.034),
            m["mortar"],
            0.003,
        )
    sign(
        "Uphill entrance plaque", x + 1.58, -0.410, high + 0.255, 1.11, "UPPER COURT", m
    )
    sign(
        "Downhill entrance plaque",
        x - 1.68,
        -0.410,
        low - 0.258,
        1.29,
        "LOWER RECEIVERS",
        m,
    )
    return {
        "upper": sill("Common upper sill", x + 1.56, high, 1.55, "upper", m),
        "lower": sill("Common lower sill", x - 1.64, low, 1.46, "lower", m),
        "gauge": ruler(x + CROSS_GAUGE_X, low - 0.20, m),
    }


def lights() -> tuple[Object, ...]:
    return (area((0, -2, 4), 4.4, 320), area((0, -2, 2), 2.9, 110))


def select_lights(role: int, world: World, light_objects: tuple[Object, ...]) -> None:
    x, _, z = film(role, world)
    for lamp, dx, dy, dz in zip(
        light_objects, (-1.1, 1.36), (-3.2, -2.40), (2.15, 0.79), strict=True
    ):
        lamp.location = (x + dx, dy, z + dz)
        lamp.rotation_euler = (
            (Vector((x, 0.05, z)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
