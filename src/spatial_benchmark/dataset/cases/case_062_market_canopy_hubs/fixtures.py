"""Materials and chart-oriented physical workshop parts."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import cos, sin, tau

import bpy
from bpy.types import Material, Object
from mathutils import Matrix, Vector

from spatial_benchmark.blender.objects import cube

from .layout import HEIGHT, UNITS, WIDTH, tilt

P2 = tuple[float, float]
P3 = tuple[float, float, float]
Mats = dict[str, Material]


@dataclass(frozen=True)
class Chart:
    role: int

    @property
    def basis(self) -> tuple[Vector, Vector, Vector]:
        a = tilt(self.role)
        return (
            Vector((1, 0, 0)),
            Vector((0, cos(a), sin(a))),
            Vector((0, -sin(a), cos(a))),
        )

    def point(self, x: float, y: float, d: float) -> Vector:
        right, up, normal = self.basis
        return (
            right * ((x - WIDTH / 2) * UNITS)
            + up * ((HEIGHT[self.role] / 2 - y) * UNITS)
            + normal * (d * UNITS)
        )

    def projected(self, point: Vector) -> P3:
        right, up, normal = self.basis
        return (
            point.dot(right) / UNITS + WIDTH / 2,
            HEIGHT[self.role] / 2 - point.dot(up) / UNITS,
            point.dot(normal) / UNITS,
        )

    def orient(self, obj: Object) -> None:
        obj.rotation_euler = Matrix(self.basis).transposed().to_euler()

    def block(
        self,
        name: str,
        x: float,
        y: float,
        h: float,
        dimensions: P3,
        mat: Material,
        bevel: float = 2.0,
    ) -> Object:
        obj = cube(
            name,
            self.point(x, y, h),
            tuple(a * UNITS for a in dimensions),
            mat,
            bevel * UNITS,
        )
        self.orient(obj)
        return obj


def textured(
    name: str, color: P3, variation: float, roughness: float, metallic: float = 0
) -> Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Specular IOR Level"].default_value = 0.20
    if variation:
        noise = mat.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 7.0
        noise.inputs["Roughness"].default_value = 0.67
        noise.inputs["Detail"].default_value = 3
        coord = mat.node_tree.nodes.new("ShaderNodeTexCoord")
        ramp = mat.node_tree.nodes.new("ShaderNodeValToRGB")
        for flag, clip in zip((-1, 1), ramp.color_ramp.elements, strict=True):
            clip.color = (*(v * (1 + flag * variation) for v in color), 1)
        mat.node_tree.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        mat.node_tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        mat.node_tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
    return mat


def palette() -> Mats:
    values = {
        "copper": ((0.42, 0.175, 0.074), 0.28, 0.68, 0.32),
        "teal": ((0.078, 0.245, 0.190), 0.27, 0.67, 0.18),
        "trim": ((0.47, 0.36, 0.204), 0.15, 0.62, 0.27),
        "gold": ((0.59, 0.357, 0.103), 0.12, 0.55, 0.26),
        "start_seam": ((0.79, 0.46, 0.018), 0.04, 0.72, 0.03),
        "front_seam": ((0.016, 0.12, 0.79), 0.05, 0.72, 0.03),
        "rear_seam": ((0.72, 0.025, 0.29), 0.06, 0.72, 0.02),
        "tool": ((0.53, 0.29, 0.091), 0.17, 0.66, 0.33),
        "steel": ((0.68, 0.71, 0.67), 0.07, 0.53, 0.31),
        "ivory": ((0.82, 0.751, 0.54), 0, 0.59, 0.02),
        "black": ((0.009, 0.015, 0.015), 0, 0.85, 0),
        "cavity": ((0.006, 0.009, 0.010), 0, 0.98, 0),
        "shield": ((0.043, 0.051, 0.048), 0.39, 0.98, 0),
        "stitch": ((0.22, 0.238, 0.212), 0.11, 0.96, 0),
        "wood": ((0.31, 0.20, 0.122), 0.55, 0.86, 0),
        "floor": ((0.278, 0.284, 0.235), 0.30, 0.94, 0),
        "stone": ((0.356, 0.354, 0.289), 0.34, 0.91, 0),
        "darkstone": ((0.171, 0.201, 0.177), 0.35, 0.95, 0),
        "plate": ((0.043, 0.088, 0.082), 0.20, 0.71, 0.07),
        "linen": ((0.405, 0.364, 0.230), 0.43, 0.96, 0),
    }
    return {kind: textured(kind, *args) for kind, args in values.items()}


def mesh(
    name: str,
    points: Sequence[Sequence[float]],
    faces: list[tuple[int, ...]],
    mat: Material,
) -> Object:
    model = bpy.data.meshes.new(name)
    model.from_pydata(points, [], faces)
    model.update()
    obj = bpy.data.objects.new(name, model)
    model.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def prism(
    chart: Chart, name: str, outline: Sequence[P2], lo: float, hi: float, mat: Material
) -> Object:
    k = len(outline)
    points = [chart.point(x, y, h) for h in (lo, hi) for x, y in outline]
    faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    for i in range(k):
        j = (i + 1) % k
        faces.append((i, i + k, j + k, j))
    return mesh(name, points, faces, mat)


def circle(x: float, y: float, radius: float, count: int = 32) -> list[P2]:
    return [
        (x + radius * cos(tau * i / count), y + radius * sin(tau * i / count))
        for i in range(count)
    ]


def ring(
    chart: Chart,
    name: str,
    x: float,
    y: float,
    inner: float,
    outer: float,
    z: float,
    mat: Material,
) -> Object:
    n = 28
    pts = [chart.point(a, b, z) for r in (inner, outer) for a, b in circle(x, y, r, n)]
    return mesh(
        name, pts, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat
    )


def line(
    chart: Chart,
    name: str,
    points: Sequence[P2],
    h: float,
    radius: float,
    mat: Material,
    cyclic: bool = False,
) -> Object:
    spline = bpy.data.curves.new(name, "CURVE")
    spline.dimensions = "3D"
    spline.resolution_u = 1
    spline.bevel_depth = radius * UNITS
    spline.bevel_resolution = 1
    poly = spline.splines.new("POLY")
    poly.points.add(len(points) - 1)
    for control, (x, y) in zip(poly.points, points, strict=True):
        control.co = (*chart.point(x, y, h), 1)
    poly.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, spline)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def carve(stock: Object, cutter: Object) -> None:
    bpy.context.view_layer.objects.active = stock
    mod = stock.modifiers.new("Through-locator profile", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def text(chart: Chart, x: float, y: float, h: float, body: str, mat: Material) -> None:
    data = bpy.data.curves.new("Stamped hub ID", "FONT")
    data.body = body
    data.size = 47 * UNITS
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.extrude = 0.12 * UNITS
    data.materials.append(mat)
    obj = bpy.data.objects.new("Engraved hub letter " + body, data)
    obj.location = chart.point(x, y, h)
    chart.orient(obj)
    bpy.context.collection.objects.link(obj)


def lettering(chart: Chart, x: float, y: float, h: float, mark: str, m: Mats) -> None:
    chart.block("Recessed hub brass frame", x, y, h, (82, 64, 9), m["gold"], 5)
    chart.block("Black hub identifier inset", x, y, h + 5, (72, 54, 3), m["black"], 3)
    text(chart, x, y, h + 7, mark, m["ivory"])


def stock_outline(symbol: int) -> list[P2]:
    if symbol == 3:
        return [(0, -14), (15, 12), (-15, 12)]
    if symbol == 5:
        return [(0, -16), (14, 0), (0, 16), (-14, 0)]
    assert symbol == 4
    return [
        (a * 4.6, b * 4.6)
        for a, b in [
            (-1, -3),
            (1, -3),
            (1, -1),
            (3, -1),
            (3, 1),
            (1, 1),
            (1, 3),
            (-1, 3),
            (-1, 1),
            (-3, 1),
            (-3, -1),
            (-1, -1),
        ]
    ]


def stock_tag(chart: Chart, x: float, y: float, d: float, symbol: int, m: Mats) -> None:
    prism(chart, "Pale stock stamp collar", circle(x, y, 23), d, d + 3, m["ivory"])
    corners = [(x + a, y + b) for a, b in stock_outline(symbol)]
    prism(chart, "Inlaid shaped tool mark", corners, d + 3.02, d + 3.34, m["black"])
