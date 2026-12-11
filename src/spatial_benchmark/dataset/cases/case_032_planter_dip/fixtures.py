"""Workshop fixtures, centimetre rules and a cavity-shaped liquid mesh."""

from math import pi

import bmesh
import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.materials import wood_material
from spatial_benchmark.dataset.cases.case_032_planter_dip.layout import (
    BOARD_FOOTPRINT,
    STONE_FRONT,
    STONE_LEFT,
    TANK_HEIGHT,
    WINDOW,
    World,
)

Point = tuple[float, float, float]
Span = tuple[float, float]
MaterialSet = dict[str, Material]


def mm(p: Point) -> Point:
    return tuple(value / 1000.0 for value in p)


def block(name: str, bounds: tuple[Span, Span, Span], material: Material) -> Object:
    center = tuple((a + b) / 2 for a, b in bounds)
    dimensions = tuple(b - a for a, b in bounds)
    return g.block(name, mm(center), mm(dimensions), material)


def round_stock(
    name: str, point: Point, radius: float, length: float, surface: Material
) -> Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=radius / 1000, depth=length / 1000, location=mm(point)
    )
    result = bpy.context.object
    result.name = name
    result.data.materials.append(surface)
    return result


def label(
    name: str,
    value: str,
    pos: Point,
    size: float,
    mat: Material,
    *,
    vertical: bool = False,
) -> None:
    text = bpy.data.curves.new(name, "FONT")
    text.body = value
    text.size = size / 1000
    text.align_x = "CENTER"
    text.align_y = "CENTER"
    obj = bpy.data.objects.new(name, text)
    obj.location = mm(pos)
    if vertical:
        obj.rotation_euler.x = pi / 2
    text.materials.append(mat)
    bpy.context.collection.objects.link(obj)


def surfaces(realistic: bool) -> MaterialSet:
    palette = {
        "wall": (0.11, 0.20, 0.18),
        "brushed": (0.45, 0.53, 0.49),
        "tank floor": (0.18, 0.254, 0.225),
        "dark": (0.057, 0.074, 0.060),
        "rule": (0.78, 0.71, 0.53),
        "ink": (0.025, 0.030, 0.024),
        "apron": (0.42, 0.44, 0.37),
        "fence": (0.37, 0.19, 0.073),
        "tile": (0.23, 0.19, 0.14),
        "cream": (0.71, 0.64, 0.43),
        "red": (0.44, 0.19, 0.10),
        "A": (0.38, 0.248, 0.122),
        "B": (0.119, 0.31, 0.242),
        "C": (0.56, 0.26, 0.124),
        "D": (0.12, 0.265, 0.48),
    }
    mats = {key: g.material(key, color) for key, color in palette.items()}
    mats["bench"] = (
        wood_material() if realistic else g.material("flat pine", (0.42, 0.26, 0.136))
    )
    mats["stone"] = mottled_stone()
    mats["glass"] = glass_panel()
    mats["liquid"] = tinted_liquid()
    return mats


def mottled_stone() -> Material:
    mat = g.material("Glazed terrazzo aggregate", (0.3, 0.28, 0.22))
    tree = mat.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 310
    noise.inputs["Detail"].default_value = 1.8
    tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    palette = tree.nodes.new("ShaderNodeValToRGB")
    palette.color_ramp.elements[0].position = 0.25
    palette.color_ramp.elements[0].color = (0.23, 0.20, 0.159, 1)
    palette.color_ramp.elements[1].position = 0.83
    palette.color_ramp.elements[1].color = (0.47, 0.424, 0.352, 1)
    tree.links.new(noise.outputs["Fac"], palette.inputs["Fac"])
    tree.links.new(palette.outputs["Color"], tree.nodes.get("Emission").inputs["Color"])
    return mat


def glass_panel() -> Material:
    material = bpy.data.materials.new("Flush nondistorting level glass")
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (0.981, 0.993, 0.989, 1)
    tree.links.new(clear.outputs[0], out.inputs[0])
    return material


def tinted_liquid() -> Material:
    material = bpy.data.materials.new("Tinted test water, clear dielectric")
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    glass = tree.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["Color"].default_value = (0.22, 0.85, 0.93, 1)
    glass.inputs["IOR"].default_value = 1.333
    glass.inputs["Roughness"].default_value = 0.015
    visible = tree.nodes.new("ShaderNodeEmission")
    visible.inputs["Color"].default_value = (0.046, 0.16, 0.194, 1)
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.78
    tree.links.new(glass.outputs[0], mix.inputs[1])
    tree.links.new(visible.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs[0])
    return material


def ruler_x(
    start: float,
    lo: int,
    hi: int,
    offset: float,
    face: float,
    mats: MaterialSet,
    *,
    vertical: bool = False,
) -> None:
    def insert(
        name: str, horizontal: Span, across: Span, height: Span, use_ink: bool
    ) -> None:
        bounds = (
            (horizontal, height, across) if vertical else (horizontal, across, height)
        )
        block(name, bounds, mats["ink" if use_ink else "rule"])

    near, far = (face - 0.8, face) if vertical else (face, face + 0.8)
    outside = (near - 0.2, near - 0.08) if vertical else (far + 0.08, far + 0.2)
    insert(
        "Centimetre rule",
        (start + lo - 5, start + hi + 5),
        (offset - 15, offset + 1),
        (near, far),
        False,
    )
    for mark in range(lo, hi + 1, 10):
        x = mark + start
        major = mark % 50 == 0
        span = 5.8 if major else 3.2
        line = 0.5 if major else 0.26
        insert(
            "Engraved fixed interval",
            (x - line, x + line),
            (offset - span, offset),
            outside,
            True,
        )
        if major:
            pos = (
                (x, near - 0.25, offset - 10.7)
                if vertical
                else (x, offset - 10.7, far + 0.25)
            )
            label(
                "Numbered ruler mark",
                str(mark // 10),
                pos,
                8.6,
                mats["ink"],
                vertical=vertical,
            )


def ruler_up(
    left: float,
    lo: int,
    hi: int,
    face: float,
    mats: MaterialSet,
    *,
    vertical: bool = False,
) -> None:
    def insert(
        name: str, horizontal: Span, along: Span, height: Span, use_ink: bool
    ) -> None:
        bounds = (
            (horizontal, height, along) if vertical else (horizontal, along, height)
        )
        block(name, bounds, mats["ink" if use_ink else "rule"])

    near, far = (face - 0.8, face) if vertical else (face, face + 0.8)
    outside = (near - 0.2, near - 0.08) if vertical else (far + 0.08, far + 0.2)
    insert(
        "Vertical centimetre rule",
        (left - 1, left + 17),
        (lo - 6, hi + 6),
        (near, far),
        False,
    )
    for mark in range(lo, hi + 1, 10):
        major = mark % 50 == 0
        span = 6.8 if major else 3.4
        line = 0.5 if major else 0.26
        insert(
            "Engraved upright interval",
            (left, left + span),
            (mark - line, mark + line),
            outside,
            True,
        )
        if major:
            pos = (
                (left + 11.6, near - 0.25, mark)
                if vertical
                else (left + 11.6, mark, far + 0.25)
            )
            label(
                "Numbered upright mark",
                str(mark // 10),
                pos,
                6,
                mats["ink"],
                vertical=vertical,
            )


def tank(world: World, mats: MaterialSet, *, bare: bool) -> None:
    x, y, z = world.tank_length, world.tank_depth, TANK_HEIGHT
    w0, w1, bottom, top = WINDOW
    wall = mats["wall"]
    block(
        "Rectangular steel tank floor",
        ((-5, x + 5), (-5, y + 5), (-6, 0)),
        mats["tank floor"],
    )
    block("Steel wall left", ((-5, 0), (0, y), (0, z)), wall)
    block("Steel wall right", ((x, x + 5), (0, y), (0, z)), wall)
    block("Steel wall rear", ((-5, x + 5), (y, y + 5), (0, z)), wall)
    for index, bounds in enumerate(
        (
            ((-5, x + 5), (-5, 0), (0, bottom)),
            ((-5, x + 5), (-5, 0), (top, z)),
            ((-5, w0), (-5, 0), (bottom, top)),
            ((w1, x + 5), (-5, 0), (bottom, top)),
        )
    ):
        block(f"Straight front wall segment {index}", bounds, wall)
    block(
        "Glazing in the front wall",
        ((w0, w1), (-4.5, -0.15), (bottom, top)),
        mats["glass"],
    )
    for edge in ((w0 - 2.5, w0 + 2), (w1 - 2, w1 + 2.5)):
        block(
            "Exterior rubber window gasket",
            (edge, (-6, -5), (bottom - 2.5, top + 2.5)),
            mats["dark"],
        )
    for edge in ((bottom - 2, bottom + 2), (top - 2, top + 2)):
        block(
            "Exterior rubber gasket rim",
            ((w0 - 2, w1 + 2), (-6, -5), edge),
            mats["dark"],
        )
    # One folded exterior serial bracket is readable from the plan and gauge cameras.
    block(
        "Bent brass identity bracket upright",
        ((-30, -5), (-9, -5), (266, 321)),
        mats["rule"],
    )
    block(
        "Bent brass identity bracket return",
        ((-30, -5), (-5, 9), (320, 322)),
        mats["rule"],
    )
    label(
        "Stamped side serial", "T3", (-17.5, -9.1, 285), 7.3, mats["ink"], vertical=True
    )
    label("Stamped top serial", "T3", (-17.5, 2, 322.1), 7.3, mats["ink"])
    if bare:
        ruler_x(0, 0, 450, -10, z + 1, mats)
        ruler_up(x + 12, 0, 300, z + 1, mats)
        for xpos in ((-13, 0), (x, x + 13)):
            block(
                "Outer tank lip with straight inside edge",
                (xpos, (-13, y + 13), (z, z + 0.6)),
                mats["brushed"],
            )
        for ypos in ((-13, 0), (y, y + 13)):
            block(
                "Outer tank lip with straight inside edge",
                ((0, x), ypos, (z, z + 0.6)),
                mats["brushed"],
            )
    else:
        for xpos in (w0 - 4, w1 + 4):
            for height in (bottom + 7, top - 7):
                screw = round_stock(
                    "Recessed stainless glazing screw",
                    (xpos, -6.2, height),
                    2.4,
                    0.6,
                    mats["brushed"],
                )
                screw.rotation_euler.x = pi / 2
        ruler_up(w1 + 10, 120, 310, -6, mats, vertical=True)
        block("Level plaque", ((131, 179), (-6, -5), (225, 242)), mats["rule"])
        label(
            "Level window plaque engraving",
            "LEVEL",
            (155, -6.3, 233.5),
            8.3,
            mats["ink"],
            vertical=True,
        )


def stone(world: World, mats: MaterialSet, *, in_tank: bool) -> None:
    left, front = (STONE_LEFT, STONE_FRONT) if in_tank else (0, 0)
    depth = float(world.depth)
    block(
        "Solid sealed footing stone",
        (
            (left, left + world.face_length),
            (front, front + depth),
            (0, world.face_height),
        ),
        mats["stone"],
    )
    if not in_tank:
        ruler_x(0, 0, 350, -8, -11.2, mats, vertical=True)
        ruler_up(-24, 0, 200, -11.2, mats, vertical=True)


def liquid(world: World, mats: MaterialSet, *, after: bool) -> None:
    depth = float(world.depth)
    x0, x1 = float(STONE_LEFT), float(STONE_LEFT + world.face_length)
    y0, y1 = float(STONE_FRONT), float(STONE_FRONT + depth)
    z, cap = float(world.after if after else world.before), float(world.face_height)
    x, y = float(world.tank_length), float(world.tank_depth)
    mesh = bpy.data.meshes.new("True rectangular fill with optional paver cavity")
    vertices: dict[Point, int] = {}
    faces: list[tuple[int, ...]] = []

    def quad(points: tuple[Point, ...]) -> None:
        faces.append(tuple(vertices.setdefault(p, len(vertices)) for p in points))

    xs, ys = (0.0, x0, x1, x), (0.0, y0, y1, y)
    for i, (a, b) in enumerate(zip(xs[:-1], xs[1:], strict=True)):
        for j, (c, d) in enumerate(zip(ys[:-1], ys[1:], strict=True)):
            near, far = (a, c), (b, d)
            quad(((*near, z), (b, c, z), (*far, z), (a, d, z)))
            height = cap if after and i == j == 1 else 0.0
            quad(((*near, height), (a, d, height), (*far, height), (b, c, height)))
        quad(((a, 0, 0), (b, 0, 0), (b, 0, z), (a, 0, z)))
        quad(((a, y, 0), (a, y, z), (b, y, z), (b, y, 0)))
    for c, d in zip(ys[:-1], ys[1:], strict=True):
        quad(((0, c, 0), (0, c, z), (0, d, z), (0, d, 0)))
        quad(((x, c, 0), (x, d, 0), (x, d, z), (x, c, z)))
    if after:
        quad(((x0, y0, 0), (x0, y0, cap), (x1, y0, cap), (x1, y0, 0)))
        quad(((x0, y1, 0), (x1, y1, 0), (x1, y1, cap), (x0, y1, cap)))
        quad(((x0, y0, 0), (x0, y1, 0), (x0, y1, cap), (x0, y0, cap)))
        quad(((x1, y0, 0), (x1, y0, cap), (x1, y1, cap), (x1, y1, 0)))
    mesh.from_pydata([mm(point) for point in vertices], [], faces)
    data = bmesh.new()
    data.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(data, faces=list(data.faces))
    if not all(edge.is_manifold for edge in data.edges):
        raise ValueError("The water body is not watertight.")
    volume = data.calc_volume(signed=False) * 10**9
    expected = x * y * z - (world.volume if after else 0)
    if abs(expected - volume) > 25:
        raise ValueError(
            f"Liquid shell differs from proved volume: {volume:.2f} vs {expected:.2f} mm³."
        )
    data.to_mesh(mesh)
    data.free()
    obj = bpy.data.objects.new("Settled volume, no gauge side reservoir", mesh)
    mesh.materials.append(mats["liquid"])
    bpy.context.collection.objects.link(obj)


def drill(obj: Object, cutter: Object) -> None:
    modifier = obj.modifiers.new("Physically recessed bore", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.object = cutter
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def socket_board(world: World, mats: MaterialSet) -> None:
    x0, x1, y0, y1 = BOARD_FOOTPRINT
    board = block(
        "Full working footprint of the setup board",
        ((x0, x1), (y0, y1), (-16, 0)),
        mats["bench"],
    )
    block("Fixed squared wooden fence", ((-22, 0), (y0, y1), (0, 17)), mats["fence"])
    positions = sorted(world.pads)
    starts, ends = (
        [0, *(x + 6.2 for x in positions)],
        [*(x - 6.2 for x in positions), 178],
    )
    for start, end in zip(starts, ends, strict=True):
        block(
            "Fine row mark on the work board",
            ((start, end), (-0.2, 0.2), (0, 0.11)),
            mats["dark"],
        )
    for label_code, x in zip("ABCD", world.pads, strict=True):
        ring = round_stock(
            f"Fixed socket surround {label_code}",
            (x, 0, 0.4),
            6.0,
            0.8,
            mats[label_code],
        )
        for component in (board, ring):
            cutter = round_stock("Bore cutter", (x, 0, -0.5), 2.7, 6.0, mats["ink"])
            drill(component, cutter)
        round_stock(
            f"Dark opening center {label_code}", (x, 0, -3.43), 2.7, 0.14, mats["ink"]
        )
        label(
            "Stamped socket insert letter",
            label_code,
            (x, -12.8, 0.16),
            8.1,
            mats["ink"],
        )
    for x in (-12, 199):
        for y in (-53, 53):
            round_stock(
                "Flush screw head in board",
                (x, y, 17.05 if x < 0 else 0.05),
                1.8,
                0.1,
                mats["brushed"],
            )
    ruler_x(0, 0, 200, -36, 0.2, mats)


def dress(role: int, mats: MaterialSet, *, extra: bool) -> list[str]:
    if role in (2, 3):
        # The close crop intentionally contains only the panel. Added bench dressing is out of shot.
        return []
    if role == 1:
        wooden = block(
            "Bench brush handle", ((-53, -31), (105, 222), (-4, 10)), mats["fence"]
        )
        for x in (-51, -46, -41, -36, -32):
            block(
                "Visible bristles on bench brush",
                ((x - 0.6, x + 0.6), (73, 107), (-4, 1)),
                mats["dark"],
            )
    elif role == 4:
        wooden = block(
            "Small scraper at right of stone",
            ((321, 340), (9, 24), (-1, 74)),
            mats["fence"],
        )
        block(
            "Flat bench scraper head",
            ((314, 347), (8.4, 9), (73, 106)),
            mats["brushed"],
        )
    else:
        wooden = block(
            "Folding rule case beyond measured stops",
            ((239, 270), (22, 69), (0, 12)),
            mats["cream"],
        )
    props = [wooden.name]
    if extra and role == 1:
        pot = round_stock(
            "Small unused terracotta pot", (522, 295, 8), 20, 24, mats["red"]
        )
        pot_inner = round_stock(
            "Terracotta pot interior cutter", (522, 295, 19), 15.5, 25, mats["ink"]
        )
        drill(pot, pot_inner)
        props.append(pot.name)
    if extra and role in (1, 5):
        x, y, z = (-35, 275, -4) if role == 1 else (222, 74, 0)
        hook = round_stock("Brass tape spool", (x, y, z + 5), 13, 10, mats["cream"])
        round_stock("Spool core", (x, y, z + 10.5), 6, 1, mats["dark"])
        props.append(hook.name)
    if extra and role == 4:
        pinch = block(
            "Folded cleaning cloth at left",
            ((-41, -20), (15, 79), (-5, 7)),
            mats["cream"],
        )
        props.append(pinch.name)
    return props
