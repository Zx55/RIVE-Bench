"""Physical paving, trench drain and public park furniture for 019."""

from dataclasses import dataclass, field
from math import cos, sin
from random import Random
from typing import Self

import bpy

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.layout import (
    BANK_ROUTE,
    BANK_START,
    BAY_NAMES,
    BAYS,
    BEAM_DEPTH,
    DRAIN_WIDTH,
    FRAME_HEIGHT,
    GROUND_EXTENT,
    GROUND_TILE,
    PORTAL_FRONT_Y,
    PORTAL_POST_SPAN,
    REPAIR_JOINTS,
    REPAIR_RETURN,
    REPAIR_RUN,
    REPEATED_STUDS,
    ROUTE,
    SHARED_STUDS,
    Point,
    World,
    closed_edges,
    intersections,
    route_y,
)

P3 = tuple[float, float, float]
Color = tuple[float, float, float]
Obj = bpy.types.Object
Material = bpy.types.Material
Bounds = tuple[float, float, float, float]
FLOOR_MARK_Y = BANK_START[1] + 440
STRIPE_Z = 0.0038
DRAIN_EDGE_Z = 0.002
TAB_LOW = FRAME_HEIGHT - 23
TAB_HIGH = FRAME_HEIGHT + 23


@dataclass
class MeshFaces:
    vertices: list[P3] = field(default_factory=list)
    faces: list[tuple[int, ...]] = field(default_factory=list)
    indices: list[int] = field(default_factory=list)

    def face(self: Self, corners: tuple[P3, ...], material: int = 0) -> None:
        start = len(self.vertices)
        self.vertices.extend(corners)
        self.faces.append(tuple(range(start, start + len(corners))))
        self.indices.append(material)

    def top(self: Self, bounds: Bounds, z: float, material: int = 0) -> None:
        x0, y0, x1, y1 = bounds
        self.face(((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)), material)

    def link(self: Self, name: str, materials: tuple[Material, ...]) -> Obj:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        for material in materials:
            obj.data.materials.append(material)
        for face, index in zip(mesh.polygons, self.indices, strict=True):
            face.material_index = index
        return obj


def mat(name: str, color: Color, roughness: float, textured: bool = False) -> Material:
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    result.use_nodes = True
    tree = result.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    if textured:
        coordinates = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 43
        noise.inputs["Detail"].default_value = 3
        tree.links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.12
        ramp.color_ramp.elements[1].position = 0.88
        for element, factor in zip(ramp.color_ramp.elements, (0.58, 1.26), strict=True):
            element.color = (*(min(1, c * factor) for c in color), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.24
        bump.inputs["Distance"].default_value = 0.009
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return result


def palette(realistic: bool) -> dict[str, Material]:
    sources = {
        "grout": ((0.135, 0.124, 0.103), 0.98),
        "trench": ((0.018, 0.026, 0.025), 0.88),
        "iron": ((0.062, 0.080, 0.075), 0.71),
        "slats": ((0.094, 0.128, 0.121), 0.66),
        "gold": ((0.72, 0.345, 0.066), 0.70),
        "gold-edge": ((0.36, 0.159, 0.033), 0.83),
        "yellow": ((0.94, 0.64, 0.027), 0.64),
        "plate": ((0.34, 0.40, 0.38), 0.70),
        "denim": ((0.195, 0.23, 0.207), 0.65),
        "porcelain": ((0.72, 0.705, 0.60), 0.74),
        "patch": ((0.173, 0.205, 0.198), 0.92),
        "pot": ((0.37, 0.153, 0.085), 0.88),
        "sand": ((0.357, 0.315, 0.235), 0.93),
        "soil": ((0.106, 0.070, 0.045), 1.0),
        "leaf1": ((0.141, 0.264, 0.069), 0.92),
        "leaf2": ((0.077, 0.186, 0.054), 0.93),
        "leaf3": ((0.165, 0.238, 0.085), 0.93),
        "wood": ((0.27, 0.155, 0.091), 0.91),
        "canopy": ((0.188, 0.299, 0.249), 0.96),
        "A": ((0.043, 0.255, 0.116), 0.76),
        "B": ((0.70, 0.226, 0.024), 0.76),
        "C": ((0.50, 0.054, 0.045), 0.76),
        "D": ((0.049, 0.212, 0.48), 0.76),
    }
    result = {
        key: mat(
            key,
            color,
            roughness,
            realistic
            and key not in {"gold", "yellow", "porcelain", "A", "B", "C", "D"},
        )
        for key, (color, roughness) in sources.items()
    }
    for i, color in enumerate(
        (
            (0.38, 0.34, 0.29),
            (0.42, 0.378, 0.329),
            (0.338, 0.319, 0.274),
            (0.401, 0.378, 0.325),
            (0.36, 0.354, 0.314),
            (0.45, 0.407, 0.356),
            (0.39, 0.385, 0.342),
        )
    ):
        result[f"paver{i}"] = mat(f"Granite tile {i}", color, 0.96, realistic)
    return result


def no_secondary(obj: Obj) -> None:
    obj.visible_glossy = False
    obj.visible_diffuse = False
    obj.visible_shadow = False


def slot_box(a: Point, b: Point) -> Bounds:
    width = DRAIN_WIDTH / 2
    return (
        min(a[0], b[0]) - width,
        min(a[1], b[1]) - width,
        max(a[0], b[0]) + width,
        max(a[1], b[1]) + width,
    )


def meter(row: tuple[float, ...]) -> tuple[float, ...]:
    return tuple(float(value) / 1000 for value in row)


def cut_tile(tile: Bounds, slots: list[Bounds]) -> tuple[Bounds, ...]:
    x0, y0, x1, y1 = tile
    near = [
        slot
        for slot in slots
        if slot[0] < x1 and x0 < slot[2] and slot[1] < y1 and y0 < slot[3]
    ]
    if not near:
        return (tile,)
    cols, rows = {x0, x1}, {y0, y1}
    for left, low, right, high in near:
        cols.update(v for v in (left, right) if x0 < v < x1)
        rows.update(v for v in (low, high) if y0 < v < y1)
    pieces = []
    xs, ys = sorted(cols), sorted(rows)
    for left, right in zip(xs, xs[1:]):
        for low, high in zip(ys, ys[1:]):
            u, v = (left + right) / 2, (low + high) / 2
            if not any(a < u < b and c < v < d for a, c, b, d in near):
                pieces.append((left, low, right, high))
    return tuple(pieces)


def pavement(world: World, mats: dict[str, Material]) -> Obj:
    slots = [slot_box(a, b) for a, b in closed_edges(world.curve())]
    x0, y0, x1, y1 = GROUND_EXTENT
    dx, dy = GROUND_TILE
    mesh = MeshFaces()
    random = Random(381)
    for x in range(x0, x1, dx):
        for y in range(y0, y1, dy):
            material = random.randrange(7)
            tile = (x + 4, y + 4, x + dx - 4, y + dy - 4)
            for cut in cut_tile(tile, slots):
                mesh.top(meter(cut), 0.0, material)
    obj = mesh.link(
        "Granite flagstones cut around the recessed grate",
        tuple(mats[f"paver{i}"] for i in range(7)),
    )
    # The clear view changes at modified drain faces. Keep environment illumination fixed.
    no_secondary(obj)
    return obj


def drains(world: World, mats: dict[str, Material]) -> Obj:
    mesh = MeshFaces()
    half = DRAIN_WIDTH / 2
    canonical_edges = sorted(
        tuple(sorted(edge)) for edge in closed_edges(world.curve())
    )
    for (x0, y0), (x1, y1) in canonical_edges:
        mesh.top(meter(slot_box((x0, y0), (x1, y1))), -0.039, 0)
        if x0 == x1:
            for sign in (-1, 1):
                left, right = sorted((x0 + sign * half, x0 + sign * (half - 11)))
                mesh.top(meter((left, y0, right, y1)), DRAIN_EDGE_Z, 1)
            for y in range((y0 + 82) // 83 * 83, y1, 83):
                mesh.top(
                    meter((x0 - half + 10, y - 9, x0 + half - 10, y + 9)), -0.002, 2
                )
        else:
            for sign in (-1, 1):
                low, high = sorted((y0 + sign * half, y0 + sign * (half - 11)))
                mesh.top(meter((x0, low, x1, high)), DRAIN_EDGE_Z, 1)
            for x in range((x0 + 82) // 83 * 83, x1, 83):
                mesh.top(
                    meter((x - 9, y0 - half + 10, x + 9, y0 + half - 10)), -0.002, 2
                )
    obj = mesh.link(
        "Recessed dark slotted steel trench",
        (mats["trench"], mats["iron"], mats["slats"]),
    )
    no_secondary(obj)
    return obj


def ribbon(
    mesh: MeshFaces, p: Point, q: Point, width: float, z: float, material: int
) -> None:
    x1, y1 = meter(p)
    x2, y2 = meter(q)
    dy = width / 2
    # Cross-sections follow the same vertical chart at both sides of a bend.
    # Pieces then meet continuously and stop flush against the grate sides.
    mesh.face(
        (
            (x1, y1 + dy, z),
            (x1, y1 - dy, z),
            (x2, y2 - dy, z),
            (x2, y2 + dy, z),
        ),
        material,
    )


def bronze(world: World, mats: dict[str, Material]) -> Obj:
    mesh = MeshFaces()
    margin = DRAIN_WIDTH // 2
    for path in (ROUTE, BANK_ROUTE):
        breaks = [int(x) for x, _ in intersections(path, world.curve())]
        for a, b in zip(path, path[1:]):
            cuts = sorted(
                {
                    a[0],
                    b[0],
                    *(
                        max(a[0], min(b[0], x + offset))
                        for x in breaks
                        for offset in (-margin, margin)
                    ),
                }
            )
            for left, right in zip(cuts, cuts[1:]):
                if any(x - margin < (left + right) / 2 < x + margin for x in breaks):
                    continue
                p, q = (
                    (left, round(route_y(path, left))),
                    (right, round(route_y(path, right))),
                )
                ribbon(mesh, p, q, 0.079, STRIPE_Z - 0.001, 0)
                ribbon(mesh, p, q, 0.058, STRIPE_Z, 1)
    obj = mesh.link(
        "Continuous bronze inlay with sight-matched grate crossings",
        (mats["gold-edge"], mats["gold"]),
    )
    no_secondary(obj)
    return obj


def marking(
    label: str, point: P3, size: float, material: Material, front: bool = False
) -> Obj:
    curve = bpy.data.curves.new(f"Engraved {label}", "FONT")
    curve.body = label
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.materials.append(material)
    text = bpy.data.objects.new(f"Inscription {label}", curve)
    bpy.context.collection.objects.link(text)
    text.location = point
    if front:
        text.rotation_euler.x = 1.5707963268
    return text


def outside_anchors(mats: dict[str, Material]) -> None:
    x, y = meter(ROUTE[0])
    cube(
        "Striped outside service sill",
        (x - 0.245, y, 0.021),
        (0.49, 0.66, 0.038),
        mats["iron"],
        0.012,
    )
    for j in range(4):
        cube(
            "Striped service sill pale keeper",
            (x - 0.428 + j * 0.103, y, 0.045),
            (0.055, 0.54, 0.010),
            mats["plate"],
            0.004,
        )
    marking("SERVICE ENTRY", (0.61, -1.14, 0.004), 0.16, mats["porcelain"])
    x, y = meter(BANK_START)
    cube(
        "Checkered outside sill base",
        (x - 0.362, y, 0.015),
        (0.73, 0.72, 0.026),
        mats["patch"],
        0.005,
    )
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                cube(
                    "Pale exterior checker tile",
                    (x - 0.62 + i * 0.175, y - 0.262 + j * 0.175, 0.033),
                    (0.163, 0.163, 0.013),
                    mats["porcelain"],
                    0.006,
                )
    marking("ENTRY", (31.1, -0.93, 0.005), 0.165, mats["porcelain"])
    x, y = meter(ROUTE[-1])
    cylinder(
        "Round survey socket outer collar", (x, y, 0.018), 0.205, 0.035, mats["iron"]
    )
    cylinder(
        "Round survey socket brass flange", (x, y, 0.049), 0.148, 0.027, mats["gold"]
    )
    cylinder(
        "Round survey socket central bore", (x, y, 0.064), 0.061, 0.006, mats["trench"]
    )
    marking("SURVEY", (23.68, 1.1, 0.005), 0.16, mats["porcelain"])


def bay_finishes(mats: dict[str, Material]) -> dict[str, Obj]:
    beams = {}
    front = PORTAL_FRONT_Y / 1000
    for bay, xpos in BAYS.items():
        x, y = xpos / 1000, FLOOR_MARK_Y / 1000
        cylinder(f"Floor badge {bay}", (x, y, 0.015), 0.232, 0.025, mats[bay])
        marking(bay, (x, y, 0.029), 0.213, mats["porcelain"])
        marking(BAY_NAMES[bay].upper(), (x, -0.89, 0.003), 0.173, mats["porcelain"])
        for sign in (-1, 1):
            post = x + sign * PORTAL_POST_SPAN / 1000
            cube(
                f"Steel post {bay}",
                (post, front + 0.052, 1.45),
                (0.136, 0.128, 2.90),
                mats["plate"],
                0.008,
            )
            cube(
                f"Locating yellow tab {bay}",
                (post, front - 0.019, FRAME_HEIGHT / 1000),
                (0.152, 0.019, (TAB_HIGH - TAB_LOW) / 1000),
                mats["yellow"],
                0.002,
            )
            cube(
                f"Post shoe {bay}",
                (post, front + 0.066, 0.040),
                (0.272, 0.283, 0.080),
                mats["iron"],
                0.008,
            )
        cube(
            f"Fixed side frame crosspiece {bay}",
            (x, front + 0.064, 2.86),
            (1.88, 0.23, 0.16),
            mats["iron"],
            0.01,
        )
        cube(
            f"Permanent portal plaque {bay}",
            (x, front - 0.018, 2.69),
            (0.87, 0.025, 0.232),
            mats[bay],
            0.011,
        )
        marking(
            f"{bay}   {BAY_NAMES[bay].upper()}",
            (x, front - 0.036, 2.687),
            0.126,
            mats["porcelain"],
            front=True,
        )
        beam = cube(
            f"Clearance beam {bay}",
            (x, front + 0.034, 1.75),
            (1.66, 0.11, BEAM_DEPTH / 1000),
            mats["denim"],
            0,
        )
        no_secondary(beam)
        beams[bay] = beam
    return beams


def plant(
    mats: dict[str, Material], x: float, y: float, r: float, square: bool, seed: int
) -> None:
    if square:
        cube(
            "Terracotta square planter",
            (x, y, 0.18),
            (r * 2, r * 2, 0.36),
            mats["pot"],
            0.027,
        )
        cube(
            "Dark planter soil",
            (x, y, 0.357),
            (r * 1.79, r * 1.79, 0.012),
            mats["soil"],
            0.005,
        )
    else:
        cylinder("Stone planter rim", (x, y, 0.18), r, 0.36, mats["sand"])
        cylinder("Stone planter soil", (x, y, 0.359), r * 0.85, 0.012, mats["soil"])
    rng = Random(seed)
    for i in range(16):
        theta = i * 2.39996
        length = r * rng.uniform(0.14, 0.72)
        position = (
            x + cos(theta) * length,
            y + sin(theta) * length,
            rng.uniform(0.41, 0.64),
        )
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1, radius=rng.uniform(0.079, 0.143), location=position
        )
        leaf = bpy.context.object
        leaf.name = "Grown leaf cluster"
        leaf.scale = (1.2, 0.92, rng.uniform(0.65, 1.18))
        leaf.data.materials.append(mats[f"leaf{1 + i % 3}"])


def landmarks(mats: dict[str, Material]) -> None:
    for a, b in (*SHARED_STUDS, *REPEATED_STUDS):
        x, y = a / 1000, b / 1000
        cylinder(
            "Cream survey inspection stud",
            (x, y, 0.018),
            0.069,
            0.035,
            mats["porcelain"],
        )
        cylinder(
            "Cream stud center fastening", (x, y, 0.039), 0.012, 0.010, mats["iron"]
        )
    for name, (x, y, hand) in REPAIR_JOINTS.items():
        cube(
            f"{name} asphalt repair seam",
            ((x - REPAIR_RUN / 2) / 1000, y / 1000, 0.008),
            (REPAIR_RUN / 1000, 0.042, 0.014),
            mats["iron"],
            0.004,
        )
        cube(
            f"{name} asphalt turned seam",
            (x / 1000, (y + hand * REPAIR_RETURN / 2) / 1000, 0.008),
            (0.042, REPAIR_RETURN / 1000, 0.014),
            mats["iron"],
            0.004,
        )
    plant(mats, 9.615, 1.445, 0.329, True, 21)
    cylinder(
        "Round stone under the terracotta planter",
        (10.15, 1.40, 0.032),
        0.146,
        0.064,
        mats["sand"],
    )
    for x in (14.11, 14.76):
        cube(
            "Dark replacement paving slab",
            (x, 1.184, 0.012),
            (0.52, 0.334, 0.021),
            mats["patch"],
            0.004,
        )
    cylinder("Round maintenance lid", (19.18, 1.475, 0.016), 0.246, 0.03, mats["denim"])
    cube(
        "Maintenance lid lifting slot",
        (19.18, 1.475, 0.034),
        (0.23, 0.035, 0.006),
        mats["iron"],
        0.002,
    )
    for x, y in ((18.94, 1.12), (19.62, 1.62)):
        cube(
            "Yellow paving index stone",
            (x, y, 0.017),
            (0.14, 0.132, 0.028),
            mats["yellow"],
            0.006,
        )


def bench(mats: dict[str, Material], x: float, y: float) -> None:
    for foot in (x - 0.51, x + 0.51):
        cube(
            "Bench cast metal support",
            (foot, y, 0.205),
            (0.093, 0.38, 0.405),
            mats["iron"],
            0.012,
        )
    for offset in (-0.18, -0.092, 0, 0.092, 0.18):
        cube(
            "Bench hardwood seat slat",
            (x, y + offset, 0.415),
            (1.34, 0.068, 0.037),
            mats["wood"],
            0.008,
        )


def park_props(mats: dict[str, Material], extra: bool) -> None:
    bench(mats, 17.44, 1.51)
    for x in (6.66, 8.06):
        for y in (1.64, 2.24):
            cube(
                "Service canopy post",
                (x, y, 0.82),
                (0.06, 0.06, 1.64),
                mats["plate"],
                0.006,
            )
    cube(
        "Small park service canopy",
        (7.35, 1.93, 1.71),
        (1.50, 0.72, 0.11),
        mats["canopy"],
        0.038,
    )
    for x in (33, 36, 39, 42, 45):
        cube(
            "Hedge tank along staging border",
            (x, 4.28, 1.0),
            (2.84, 0.53, 2.0),
            mats["leaf2"],
            0.18,
        )
        for y in (3.77, 4.65):
            cube(
                "Staging border kerb",
                (x, y, 0.09),
                (2.96, 0.16, 0.18),
                mats["sand"],
                0.032,
            )
    if extra:
        for count, (x, y, radius) in enumerate(
            (
                (0.12, 1.54, 0.31),
                (2.91, -1.66, 0.37),
                (6.84, -1.88, 0.36),
                (11.02, -1.75, 0.337),
                (15.48, -1.67, 0.41),
                (23.03, 1.75, 0.37),
                (32.17, -1.71, 0.30),
                (44.18, -1.68, 0.33),
            )
        ):
            plant(mats, x, y, radius, False, 52 + 5 * count)
        bench(mats, 11.05, 1.83)
        bench(mats, 37.0, -1.95)
