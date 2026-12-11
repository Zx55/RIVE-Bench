"""Build the connected stairs, exterior masonry and physical evidence details."""

from math import pi

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import (
    FACADE_Y,
    MARKS,
    OPTIONS,
    RISE,
    START_X,
    TER_X,
    TREAD,
    Point,
    World,
    passages,
    shift,
    window_x,
)

Material = bpy.types.Material
Object = bpy.types.Object
Palette = dict[str, Material]


def linear(channel: int) -> float:
    normalized = channel / 255
    return (
        normalized / 12.92
        if normalized < 0.04045
        else ((normalized + 0.055) / 1.055) ** 2.4
    )


def palette(prototype: bool) -> Palette:
    nominal = {
        "plaster": (0.65, 0.595, 0.515),
        "plaster_dark": (0.47, 0.45, 0.40),
        "floor": (0.31, 0.293, 0.242),
        "concrete": (0.51, 0.474, 0.417),
        "stone_0": (0.53, 0.490, 0.386),
        "stone_1": (0.49, 0.453, 0.37),
        "stone_2": (0.56, 0.511, 0.415),
        "frame": (0.113, 0.15, 0.153),
        "glazing": (0.18, 0.29, 0.31),
        "cream": (0.73, 0.67, 0.52),
        "paint": (0.059, 0.24, 0.27),
        "oak": (0.30, 0.145, 0.063),
        "metal": (0.22, 0.235, 0.239),
        "sign": (0.66, 0.685, 0.658),
        "ink": (0.019, 0.026, 0.025),
        "copper": (0.46, 0.253, 0.119),
        "pot": (0.42, 0.12, 0.08),
        "leaf_dark": (0.045, 0.12, 0.025),
        "leaf": (0.125, 0.211, 0.05),
    }
    return {k: g.material(k, tuple(map(linear, v))) for k, v in MARKS.items()} | {
        k: g.material(k, v, shader="emission" if prototype else "diffuse")
        for k, v in nominal.items()
    }


def box(name: str, a: Point, b: Point, mat: Material, bevel: float = 0) -> Object:
    origin = tuple((x + y) / 2 for x, y in zip(a, b, strict=True))
    width = tuple(y - x for x, y in zip(a, b, strict=True))
    return cube(name, origin, width, mat, bevel)


def local(
    name: str, origin: Point, a: Point, b: Point, mat: Material, bevel: float = 0
) -> Object:
    return box(name, shift(origin, a), shift(origin, b), mat, bevel)


def rod(name: str, a: Point, b: Point, width: float, mat: Material) -> None:
    aa, bb = Vector(a), Vector(b)
    ray = bb - aa
    post = cube(name, tuple((aa + bb) / 2), (width, width, ray.length), mat, 0)
    post.rotation_euler = ray.to_track_quat("Z", "Y").to_euler()


def mesh(
    name: str,
    quads: list[tuple[Point, Point, Point, Point]],
    mats: tuple[Material, ...],
    indexes: list[int] | None = None,
) -> None:
    data = bpy.data.meshes.new(name)
    data.from_pydata(
        [p for quad in quads for p in quad],
        [],
        [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))],
    )
    data.update()
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    for mat in mats:
        ob.data.materials.append(mat)
    if indexes is not None:
        for face, index in zip(ob.data.polygons, indexes, strict=True):
            face.material_index = index


def door(name: str, origin: Point, x: float, z: float, mat: Palette) -> None:
    local(
        f"{name} frame",
        origin,
        (x - 0.60, 1.897, z),
        (x + 0.60, 2.013, z + 2.17),
        mat["frame"],
        0.012,
    )
    local(
        f"{name} blue door",
        origin,
        (x - 0.48, 1.864, z + 0.028),
        (x + 0.48, 1.916, z + 2.03),
        mat["paint"],
        0.018,
    )
    local(
        f"{name} lever",
        origin,
        (x + 0.29, 1.820, z + 0.90),
        (x + 0.44, 1.871, z + 0.937),
        mat["copper"],
        0.005,
    )


def plaque(
    name: str, origin: Point, x: float, low: float, handedness: int, mat: Palette
) -> None:
    local(
        f"{name} back plate",
        origin,
        (x - 0.30, 1.887, low + 0.51),
        (x + 0.30, 1.932, low + 1.44),
        mat["cream"],
        0.015,
    )
    dot, stripe = 1.19, 0.75
    disk = cylinder(
        f"{name} circle",
        shift(origin, (x, 1.870, low + dot)),
        0.138,
        0.021,
        mat["circle"],
    )
    disk.rotation_euler = (pi / 2, 0, 0)
    local(
        f"{name} stripe",
        origin,
        (x - 0.173, 1.850, low + stripe - 0.060),
        (x + 0.173, 1.881, low + stripe + 0.060),
        mat["teal"],
        0.007,
    )

    for side in (-1, 1):
        long_side = (-1, 1)[handedness]
        extent = 0.32 if side == long_side else 0.116
        center = x + side * 0.246
        local(
            f"{name} edge tile {side}",
            origin,
            (center - 0.055, 1.849, low + 0.975 - extent),
            (center + 0.055, 1.881, low + 0.975 + extent),
            mat["edge"],
            0.005,
        )


def landing_pair(tag: str, origin: Point, x: float, low: float, mat: Palette) -> None:
    for i, level in enumerate((0.98, 1.23), 1):
        local(
            f"{tag} turquoise bar {i}",
            origin,
            (x - 0.227, 1.883, low + level),
            (x + 0.227, 1.920, low + level + 0.096),
            mat["teal"],
            0.005,
        )


def step_noses(run: str, count: int) -> list[str]:
    return [f"{run} nosing {i:02}" for i in range(1, count + 1)]


def run_step_point(anchor: Point, start: float, sign: int, index: int) -> Point:
    edge = start + sign * (index - 1) * TREAD
    return shift(anchor, (edge + sign * 0.041, 0.62, index * RISE + 0.0045))


def flight(
    run: str, origin: Point, start: float, count: int, sign: int, mat: Palette
) -> float:
    names = step_noses(run, count)
    for index, name in enumerate(names, 1):
        edge = start + sign * (index - 1) * TREAD
        a, b = sorted((edge, edge + sign * TREAD))
        level = index * RISE
        local(
            f"{run} tread and riser {index:02}",
            origin,
            (a, 0, -0.12),
            (b, 1.69, level),
            mat["concrete"],
            0,
        )
        first, last = sorted((edge - sign * 0.006, edge + sign * 0.082))
        local(
            name,
            origin,
            (first, -0.025, level - 0.058),
            (last, 1.695, level + 0.004),
            mat["nose"],
            0,
        )

    end = start + sign * count * TREAD
    low, high = sorted((end, end + sign * 1.82))
    elevation = count * RISE
    local(
        f"{run} upper landing",
        origin,
        (low, -0.05, elevation - 0.23),
        (high, 1.97, elevation),
        mat["concrete"],
        0,
    )
    local(
        f"{run} landing support",
        origin,
        (low + 0.085, 0.09, -0.12),
        (high - 0.085, 1.89, elevation - 0.23),
        mat["plaster_dark"],
        0,
    )
    local(
        f"{run} upper landing guard rail",
        origin,
        (low + 0.09, -0.079, elevation + 0.91),
        (high - 0.085, -0.025, elevation + 0.955),
        mat["oak"],
    )
    for j, x in enumerate((low + 0.139, high - 0.125), 1):
        local(
            f"{run} upper landing guard post {j}",
            origin,
            (x - 0.014, -0.073, elevation),
            (x + 0.014, -0.031, elevation + 0.918),
            mat["metal"],
        )
    door(run, origin, (high + low) / 2, elevation, mat)
    rail_low = shift(origin, (start, 1.82, 0.89))
    rail_high = shift(origin, (end, 1.82, elevation + 0.89))
    rod(f"{run} oak rail", rail_low, rail_high, 0.042, mat["oak"])
    for index in range(0, count + 1, 3):
        x = start + sign * index * TREAD
        z = index * RISE
        rod(
            f"{run} rail support {index}",
            shift(origin, (x, 1.80, z + 0.71)),
            shift(origin, (x, 1.94, z + 0.77)),
            0.025,
            mat["metal"],
        )
    return end


def room_shell(
    tag: str,
    origin: Point,
    depth: float,
    left: float,
    right: float,
    mat: Palette,
    side_openings: tuple[float | None, float | None],
) -> None:
    local(
        f"{tag} slate floor",
        origin,
        (left, -depth, -0.30),
        (right, 2.04, 0),
        mat["floor"],
    )
    local(
        f"{tag} back wall",
        origin,
        (left, 1.994, 0),
        (right, 2.18, 5.86),
        mat["plaster"],
    )
    local(
        f"{tag} closed ceiling",
        origin,
        (left - 0.15, -depth - 0.13, 5.861),
        (right + 0.15, 2.20, 6.02),
        mat["plaster_dark"],
    )
    limits = ((left - 0.12, left), (right, right + 0.12))
    for index, ((xa, xb), opening) in enumerate(
        zip(limits, side_openings, strict=True)
    ):
        sections = [(-depth, 2.14, 0.0, 5.86)]
        if opening is not None:
            sections = [
                (-depth, 0.17, 0.0, 5.86),
                (1.43, 2.14, 0.0, 5.86),
                (0.17, 1.43, opening + 2.15, 5.86),
            ]
            if opening > 0:
                sections.append((0.17, 1.43, 0.0, opening))
        for j, (ya, yb, za, zb) in enumerate(sections):
            local(
                f"{tag} wing wall {index}.{j}",
                origin,
                (xa, ya, za),
                (xb, yb, zb),
                mat["plaster"],
            )
    for row in (0.0, 3.08):
        local(
            f"{tag} stone moulding",
            origin,
            (left, 1.965, row),
            (right, 2.01, row + 0.052),
            mat["plaster_dark"],
            0,
        )
    tiles = []
    for i in range(round((right - left) / 0.85)):
        x = left + i * 0.85
        tiles.append(
            tuple(
                shift(origin, p)
                for p in (
                    (x, -depth, 0.001),
                    (x + 0.011, -depth, 0.001),
                    (x + 0.011, 1.96, 0.001),
                    (x, 1.96, 0.001),
                )
            )
        )
    mesh(f"{tag} floor joint mesh", tiles, (mat["plaster_dark"],))


def label(
    name: str, text: str, location: Point, size: float, mat: Material, side: int
) -> None:
    body = bpy.data.curves.new(name, "FONT")
    body.body = text
    body.size = size
    body.align_x = "CENTER"
    body.align_y = "CENTER"
    obj = bpy.data.objects.new(name, body)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (pi / 2, 0, pi if side > 0 else 0)
    body.materials.append(mat)


def art(tag: str, anchor: Point, x: float, z: float, mat: Palette) -> None:
    local(
        tag,
        anchor,
        (x - 0.49, 1.929, z - 0.31),
        (x + 0.49, 1.992, z + 0.31),
        mat["oak"],
        0.02,
    )
    local(
        f"{tag} print",
        anchor,
        (x - 0.43, 1.899, z - 0.25),
        (x + 0.43, 1.929, z + 0.25),
        mat["cream"],
        0.01,
    )
    for i, width in enumerate((0.14, 0.23, 0.11)):
        a = x - 0.31 + i * 0.25
        local(
            f"{tag} paint {i}",
            anchor,
            (a, 1.895, z - 0.166),
            (a + width, 1.905, z + 0.07 + i * 0.039),
            mat[["copper", "paint", "leaf"][i]],
        )


def bench(name: str, origin: Point, x: float, y: float, mat: Palette) -> None:
    local(
        f"{name} seat",
        origin,
        (x - 0.63, y - 0.16, 0.43),
        (x + 0.63, y + 0.22, 0.51),
        mat["oak"],
        0.035,
    )
    for i in (-0.46, 0.46):
        local(
            f"{name} legs",
            origin,
            (x + i - 0.04, y - 0.11, 0.0),
            (x + i + 0.04, y + 0.16, 0.43),
            mat["metal"],
            0.009,
        )


def foliage(name: str, xyz: Point, mat: Palette) -> None:
    x, y, z = xyz
    cylinder(f"{name} terra cotta pot", (x, y, z + 0.134), 0.208, 0.268, mat["pot"])
    for i, (dx, dy, dz, r) in enumerate(
        (
            (0, 0, 0.61, 0.18),
            (0.16, 0.1, 0.54, 0.14),
            (-0.18, 0.03, 0.43, 0.158),
            (0.03, -0.16, 0.45, 0.161),
        )
    ):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2, radius=r, location=(x + dx, y + dy, z + dz)
        )
        ob = bpy.context.object
        ob.name = f"{name} leaf {i}"
        ob.scale = (0.92, 0.89, 1.23)
        ob.data.materials.append(mat["leaf" if i % 2 else "leaf_dark"])


def tag_new(old: set[Object], role: int) -> None:
    for ob in bpy.context.scene.objects:
        if ob not in old:
            ob["source_room"] = role


def interior(world: World, mat: Palette, dressed: bool, clutter: bool) -> None:
    anchor, split, ret = world.render_origins()
    before = set(bpy.context.scene.objects)
    room_shell(
        "Lower public stair hall",
        anchor,
        10.3,
        -5.6,
        5.8,
        mat,
        (None, world.approach * RISE),
    )
    end = flight("Approach", anchor, START_X, world.approach, 1, mat)
    landing_pair("Approach", anchor, end + 0.14, world.approach * RISE, mat)
    if dressed:
        art("Exhibition print", anchor, -3.95, 2.0, mat)
        bench("Lower hall waiting bench", anchor, -4.12, 0.3, mat)
    if clutter:
        foliage("Approach fern", shift(anchor, (3.30, 1.55, 0)), mat)
    tag_new(before, 1)

    before = set(bpy.context.scene.objects)
    room_shell(
        "Split exhibition gallery",
        split,
        16.1,
        -7.05,
        7.05,
        mat,
        tuple(rises * RISE for rises in world.split),
    )
    landing_pair("Gallery", split, 0, 0, mat)
    for i, sign in enumerate((-1, 1)):
        end = flight(
            ("Left branch", "Right branch")[i],
            split,
            1.4 * sign,
            world.split[i],
            sign,
            mat,
        )
        plaque(
            ("Left alcove", "Right alcove")[i],
            split,
            end + sign * 0.25,
            world.split[i] * RISE,
            i,
            mat,
        )
        xa, xb = sorted((end + sign * 1.81, sign * 8.12))
        top = world.split[i] * RISE
        local(
            f"Split balcony {i} fixed vestibule slab",
            split,
            (xa, 0.035, top - 0.229),
            (xb, 1.55, top - 0.001),
            mat["concrete"],
        )
        local(
            f"Split balcony {i} fixed masonry support",
            split,
            (xa + 0.02, 0.026, -0.28),
            (xb - 0.02, 1.567, top - 0.23),
            mat["plaster_dark"],
        )
        xa, xb = sorted((sign * 7.45, sign * 7.58))
        local(
            f"Split balcony {i} privacy return",
            split,
            (xa, 1.49, top - 0.15),
            (xb, 3.76, top + 2.2),
            mat["plaster"],
        )
    if dressed:
        art("Gallery print", split, 0, 2.53, mat)
    if clutter:
        foliage("Gallery fern", shift(split, (-0.60, 1.70, 0)), mat)
    tag_new(before, 2)

    before = set(bpy.context.scene.objects)
    room_shell(
        "Return stair hall", ret, 10.3, -5.6, 5.8, mat, (0.0, world.return_rises * RISE)
    )
    final = flight("Return", ret, START_X, world.return_rises, 1, mat)
    door("Return entrance", ret, -3.85, 0, mat)
    plaque("Return entrance panel", ret, -2.86, 0, world.branch, mat)
    if dressed:
        art("Return art print", ret, -4.50, 2.49, mat)
        bench("Exit hall waiting bench", ret, final + 2.09, -0.10, mat)
    if clutter:
        foliage("Return fern", shift(ret, (3.55, 1.63, 0)), mat)
    tag_new(before, 3)


def corridor_meshes(world: World, mat: Palette) -> None:
    for index, run in enumerate(passages(world), 1):
        for j, (a, b) in enumerate(zip(run[:-1], run[1:], strict=True), 1):
            z = a[2]
            if abs(z - b[2]) > 1e-8:
                raise ValueError("A connector unexpectedly changes level.")
            lx, hx = sorted((a[0], b[0]))
            ly, hy = sorted((a[1], b[1]))
            prefix = f"Level passage {index}.{j}"
            depth = 0.174 if index == 3 and j == len(run) - 1 else 0.208
            box(
                f"{prefix} slab",
                (lx - 0.62, ly - 0.62, z - depth),
                (hx + 0.62, hy + 0.62, z - 0.002),
                mat["concrete"],
            )
            box(
                f"{prefix} support",
                ((lx + hx) / 2 - 0.16, (ly + hy) / 2 - 0.16, -0.60),
                ((lx + hx) / 2 + 0.16, (ly + hy) / 2 + 0.16, z - 0.211),
                mat["plaster_dark"],
            )


def facade_masonry(world: World, mat: Palette) -> None:
    y = FACADE_Y
    holes = [
        (x - 0.54, x + 0.54, floor * RISE, (floor * RISE) + 2.12)
        for x, (floor, _) in zip(TER_X, world.terrace_bounds, strict=True)
    ]
    cuts_x = sorted([-26.0, 26.0, *(a for h in holes for a in h[:2])])
    cuts_z = sorted([-0.7, 9.8, *(a for h in holes for a in h[2:])])
    for k, (left, right) in enumerate(zip(cuts_x[:-1], cuts_x[1:], strict=True)):
        for j, (b, t) in enumerate(zip(cuts_z[:-1], cuts_z[1:], strict=True)):
            x, z = (left + right) / 2, (b + t) / 2
            if not any(a < x < c and d < z < e for a, c, d, e in holes):
                box(
                    f"Masonry load-bearing section {k}.{j}",
                    (left, y - 0.26, b),
                    (right, y, t),
                    mat["mortar"],
                )
    quads = []
    shades = []
    for row in range(55):
        for col in range(-48, 49):
            x = col * 0.55 + (row % 2) * 0.275
            z = row * RISE
            ax, bx = max(-26, x + 0.008), min(26, x + 0.543)
            if ax >= bx:
                continue
            pieces = [(ax, bx)]
            for a, b, lo, hi in holes:
                if z + RISE <= lo or z >= hi:
                    continue
                cut = []
                for left, right in pieces:
                    if right <= a or left >= b:
                        cut.append((left, right))
                    else:
                        if left < a:
                            cut.append((left, a))
                        if right > b:
                            cut.append((b, right))
                pieces = cut
            for left, right in pieces:
                q = y + 0.001
                quads.append(
                    (
                        (left, q, z + 0.013),
                        (right, q, z + 0.013),
                        (right, q, z + RISE - 0.014),
                        (left, q, z + RISE - 0.014),
                    )
                )
                shades.append((col * 7 + row * 3 + col // 5) % 3)
    mesh(
        "Continuous relief brick faces",
        quads,
        tuple(mat[f"stone_{i}"] for i in range(3)),
        shades,
    )
    box(
        "Continuous red stone datum",
        (-26, y + 0.002, -0.235),
        (26, y + 0.023, 0),
        mat["datum"],
    )


def terrace(index: int, x: float, bounds: tuple[int, int], mat: Palette) -> None:
    y = FACADE_Y
    low, high = (value * RISE for value in bounds)
    box(
        f"Terrace {index} floor",
        (x - 1.51, y - 0.02, low - 0.195),
        (x + 1.51, y + 1.61, low),
        mat["deck"],
    )
    box(
        f"Terrace {index} canopy",
        (x - 1.70, y - 0.055, high),
        (x + 1.70, y + 1.75, high + 0.228),
        mat["canopy"],
    )
    box(
        f"Terrace {index} interior floor",
        (x - 0.57, y - 0.92, low - 0.20),
        (x + 0.57, y, low - 0.001),
        mat["concrete"],
    )
    for run in (-1, 1):
        u = x + run * 1.39
        box(
            f"Terrace {index} fascia column {run}",
            (u - 0.042, y + 1.55, low),
            (u + 0.042, y + 1.584, low + 0.99),
            mat["metal"],
        )
        box(
            f"Terrace {index} wall bracket {run}",
            (x + run * 1.20 - 0.08, y, low - 0.53),
            (x + run * 1.20 + 0.08, y + 1.13, low - 0.195),
            mat["metal"],
        )
    box(
        f"Terrace {index} front handrail",
        (x - 1.44, y + 1.535, low + 0.93),
        (x + 1.44, y + 1.60, low + 1.02),
        mat["metal"],
    )
    for offset in (-1.09, -0.75, -0.39, 0, 0.39, 0.75, 1.09):
        box(
            f"Terrace {index} vertical baluster",
            (x + offset - 0.013, y + 1.540, low),
            (x + offset + 0.015, y + 1.572, low + 0.93),
            mat["metal"],
        )
    box(
        f"Terrace {index} inner privacy wall",
        (x - 0.64, y - 1.73, low),
        (x + 0.64, y - 1.60, low + 2.24),
        mat["paint"],
    )
    box(
        f"Terrace {index} inner recess ceiling",
        (x - 0.60, y - 1.60, low + 2.14),
        (x + 0.60, y, low + 2.29),
        mat["plaster_dark"],
    )
    box(
        f"Terrace {index} inner return floor",
        (x - 0.63, y - 1.60, low - 0.21),
        (x + 0.63, y, low - 0.001),
        mat["concrete"],
    )
    box(
        f"Terrace {index} closed identical door panel",
        (x - 0.565, y + 0.018, low + 0.009),
        (x + 0.565, y + 0.060, low + 2.142),
        mat["paint"],
        0.008,
    )
    for offset in (-0.542, 0.542):
        box(
            f"Terrace {index} exterior door trim",
            (x + offset - 0.016, y + 0.011, low),
            (x + offset + 0.016, y + 0.078, low + 2.14),
            mat["frame"],
            0,
        )


def window(label_text: str, x: float, height: int, mat: Palette) -> None:
    y = FACADE_Y
    z = RISE * height
    box(
        f"Window {label_text} frame",
        (x - 0.77, y + 0.013, z),
        (x + 0.77, y + 0.07, z + 0.93),
        mat["frame"],
        0.024,
    )
    box(
        f"Window {label_text} glass",
        (x - 0.67, y + 0.069, z + 0.08),
        (x + 0.67, y + 0.102, z + 0.845),
        mat["glazing"],
        0.008,
    )
    box(
        f"Window {label_text} mullion",
        (x - 0.027, y + 0.103, z + 0.075),
        (x + 0.027, y + 0.133, z + 0.85),
        mat["metal"],
        0.004,
    )
    box(
        f"Window {label_text} sill",
        (x - 0.83, y + 0.01, z - 0.098),
        (x + 0.83, y + 0.192, z),
        mat["sill"],
        0,
    )
    box(
        f"Window {label_text} stone label",
        (x - 0.1 + 1.12 - 0.265, y + 0.012, z + 0.18),
        (x - 0.1 + 1.12 + 0.265, y + 0.041, z + 0.70),
        mat["cream"],
        0.015,
    )
    label(
        f"Window {label_text} enamel letter",
        label_text,
        (x + 1.02, y + 0.048, z + 0.44),
        0.338,
        mat["ink"],
        1,
    )


def exterior(world: World, mat: Palette, dressed: bool, clutter: bool) -> None:
    facade_masonry(world, mat)
    for i, (x, bounds) in enumerate(zip(TER_X, world.terrace_bounds, strict=True)):
        terrace(i, x, bounds, mat)
    for i, (name, height) in enumerate(zip(OPTIONS, world.sills, strict=True)):
        window(name, window_x(i), height, mat)
    box(
        "Public footpath under the continuous red datum",
        (-30, FACADE_Y - 0.45, -0.63),
        (30, FACADE_Y + 12, -0.26),
        mat["floor"],
    )
    if dressed:
        for x in (-25.3, -10.27, 10.50, 25.18):
            box(
                "Artwork facade pilaster",
                (x - 0.285, FACADE_Y + 0.01, 0),
                (x + 0.285, FACADE_Y + 0.21, 9.5),
                mat["plaster_dark"],
                0.02,
            )
    if clutter:
        for x in (-23.3, -12.0, -6.6, 7.31, 12.14, 23.90):
            foliage("Facade potted shrub", (x, FACADE_Y + 1.03, -0.26), mat)
