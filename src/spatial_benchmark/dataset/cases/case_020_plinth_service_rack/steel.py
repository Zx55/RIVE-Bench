"""Machined meshes and durable equipment markings."""

from math import cos, pi, sin

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import XYZ

Obj = bpy.types.Object
Mat = bpy.types.Material
Materials = dict[str, Mat]
XY = tuple[float, float]


def tone(name: str, color: tuple[float, float, float], grain: bool) -> Mat:
    mat = g.material(name, color, shader="diffuse")
    if grain:
        tree = mat.node_tree
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 185
        noise.inputs["Detail"].default_value = 2.4
        position = tree.nodes.new("ShaderNodeNewGeometry")
        tree.links.new(position.outputs["Position"], noise.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        for elem, factor in zip(ramp.color_ramp.elements, (0.83, 1.13), strict=True):
            elem.color = (*(value * factor for value in color), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(
            ramp.outputs["Color"], tree.nodes["Diffuse BSDF"].inputs["Color"]
        )
    return mat


def palette(grain: bool) -> Materials:
    colors = {
        "floor": (0.46, 0.43, 0.35),
        "wall": (0.67, 0.69, 0.63),
        "guide": (0.12, 0.18, 0.19),
        "beam": (0.10, 0.24, 0.24),
        "tray": (0.16, 0.26, 0.28),
        "pad": (0.51, 0.29, 0.102),
        "stem": (0.29, 0.35, 0.35),
        "shoe": (0.18, 0.19, 0.18),
        "plate": (0.40, 0.48, 0.49),
        "bore": (0.055, 0.073, 0.074),
        "chart": (0.019, 0.033, 0.037),
        "mark": (0.81, 0.78, 0.60),
        "gauge": (0.23, 0.34, 0.39),
        "pin": (0.19, 0.046, 0.012),
        "bench": (0.38, 0.29, 0.18),
        "slate": (0.24, 0.31, 0.32),
        "linen": (0.44, 0.42, 0.37),
        "wood": (0.38, 0.27, 0.17),
        "paper": (0.66, 0.56, 0.38),
        "rubber": (0.17, 0.19, 0.18),
    }
    return {name: tone(name, color, grain) for name, color in colors.items()}


def slab(
    name: str,
    xy: XY,
    width: tuple[float, float],
    lo: float,
    hi: float,
    mat: Mat,
    bevel: float = 0,
) -> Obj:
    return cube(name, (*xy, (lo + hi) / 2), (*width, hi - lo), mat, bevel=bevel)


def face_box(name: str, x: float, front: float, z: float, dims: XYZ, mat: Mat) -> Obj:
    return cube(name, (x, front + dims[1] / 2, z), dims, mat, bevel=0)


def rod(name: str, xy: XY, r: float, lo: float, hi: float, mat: Mat) -> Obj:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=128,
        radius=r,
        depth=hi - lo,
        location=(*xy, (lo + hi) / 2),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def mask_shape(
    name: str, shape: str, center: XYZ, radius: float, mat: Mat, front: bool = False
) -> Obj:
    count, phase = {
        "circle": (40, 0),
        "square": (4, pi / 4),
        "diamond": (4, 0),
        "triangle": (3, pi / 2),
    }[shape]
    points = tuple(
        (
            radius * cos(2 * pi * i / count + phase),
            radius * sin(2 * pi * i / count + phase),
        )
        for i in range(count)
    )
    return flat_mesh(name, center, points, mat, front)


def flat_mesh(
    name: str, center: XYZ, points: tuple[XY, ...], mat: Mat, front: bool = False
) -> Obj:
    x, y, z = center
    mesh = bpy.data.meshes.new(name)
    positions = (
        [(x + u, y, z + v) for u, v in points]
        if front
        else [(x + u, y + v, z) for u, v in points]
    )
    mesh.from_pydata(positions, [], [tuple(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def engrave_letter(text: str, xyz: XYZ, mat: Mat) -> Obj:
    label = bpy.data.curves.new(f"Stamped gauge {text}", "FONT")
    label.body = text
    label.size = 0.083
    label.align_x = "CENTER"
    label.align_y = "CENTER"
    obj = bpy.data.objects.new(f"Stamped gauge {text}", label)
    obj.location = xyz
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj
