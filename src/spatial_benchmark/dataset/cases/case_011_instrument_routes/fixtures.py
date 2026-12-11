"""Build lidded cases, hardware, probe arms and other workshop fixtures."""

from dataclasses import dataclass, field
from math import atan2, hypot, pi
from typing import Self

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.case import Point
from spatial_benchmark.dataset.cases.case_011_instrument_routes.layout import (
    CENTER,
    PAD,
    RIM_OUTLINE,
    RIM_SCREWS,
)

Object, Material = bpy.types.Object, bpy.types.Material
Color = tuple[float, float, float]
XY = tuple[float, float]

COLORS = {
    "slab": (0.26, 0.27, 0.25),
    "grout": (0.10, 0.116, 0.108),
    "wall": (0.55, 0.51, 0.41),
    "blue_wall": (0.15, 0.25, 0.27),
    "red_tile": (0.44, 0.20, 0.13),
    "frame": (0.24, 0.30, 0.30),
    "dark": (0.068, 0.083, 0.085),
    "alloy": (0.49, 0.53, 0.52),
    "body": (0.225, 0.29, 0.305),
    "tan": (0.59, 0.50, 0.37),
    "lid": (0.22, 0.27, 0.27),
    "copper": (0.68, 0.235, 0.085),
    "brass": (0.57, 0.37, 0.116),
    "paper": (0.78, 0.69, 0.48),
    "ivory": (0.77, 0.72, 0.59),
    "orange": (0.71, 0.233, 0.083),
    "teal": (0.061, 0.328, 0.331),
    "navy": (0.074, 0.145, 0.305),
    "yellow": (0.74, 0.54, 0.087),
    "plum": (0.38, 0.105, 0.26),
    "chalk": (0.87, 0.84, 0.70),
    "ink": (0.008, 0.014, 0.020),
    "wood": (0.43, 0.33, 0.20),
    "mat": (0.166, 0.195, 0.17),
    "probe": (0.136, 0.255, 0.286),
}


@dataclass(frozen=True)
class Mark:
    point: Point
    mesh: str


@dataclass
class Shop:
    materials: dict[str, Material]
    marks: dict[str, Mark] = field(default_factory=dict)
    probes: dict[str, Point] = field(default_factory=dict)
    hidden_pads: dict[str, Point] = field(default_factory=dict)

    def box(
        self: Self, name: str, xyz: Point, dims: Point, paint: str, bevel: float = 0.005
    ) -> Object:
        return cube(name, xyz, dims, self.materials[paint], bevel)

    def bolt(
        self: Self, name: str, xyz: Point, radius: float, depth: float, paint: str
    ) -> Object:
        return cylinder(name, xyz, radius, depth, self.materials[paint])

    def mark(self: Self, name: str, point: Point, obj: Object) -> None:
        self.marks[name] = Mark(point, obj.name)


def palette(dressed: bool) -> dict[str, Material]:
    result = {}
    for name, rgb in COLORS.items():
        mat = g.material(name, rgb, shader="diffuse")
        mat.diffuse_color = (*rgb, 1)
        if dressed and name in {"slab", "wall", "blue_wall", "lid", "body", "wood"}:
            tree = mat.node_tree
            shader = tree.nodes.get("Diffuse BSDF")
            geo = tree.nodes.new("ShaderNodeNewGeometry")
            noise = tree.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 54
            noise.inputs["Detail"].default_value = 2
            tree.links.new(geo.outputs["Position"], noise.inputs["Vector"])
            bump = tree.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.27
            bump.inputs["Distance"].default_value = 0.007
            tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        result[name] = mat
    return result


def mesh_ring(
    name: str, outer: list[XY], inner: list[XY], z: float, material: Material
) -> Object:
    n = len(outer)
    vertices = [(*point, z) for point in (*outer, *inner)]
    faces = [
        (index, (index + 1) % n, n + (index + 1) % n, n + index) for index in range(n)
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def prism(
    name: str, outline: list[XY], base: float, top: float, material: Material
) -> Object:
    n = len(outline)
    vertices = [(*point, z) for z in (base, top) for point in outline]
    caps = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    sides = [
        (index, (index + 1) % n, (index + 1) % n + n, index + n) for index in range(n)
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], caps + sides)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def offset(center: XY, u: int, v: int, sign: int, z: float) -> Point:
    return center[0] + sign * u / 1000, center[1] + sign * v / 1000, z


def case_shell(
    shop: Shop, center: XY, kit: int, sign: int, opened: bool, name: str
) -> None:
    def coords(
        profile: tuple[tuple[int, int], ...] | list[tuple[int, int]],
    ) -> list[XY]:
        return [offset(center, u, v, sign, 0)[:2] for u, v in profile]

    outer = coords(RIM_OUTLINE)
    inner = coords([(round(u * 0.936), round(v * 0.85)) for u, v in RIM_OUTLINE])
    leaf = coords([(round(u * 0.948), round(v * 0.87)) for u, v in RIM_OUTLINE])

    base = CENTER["pad_height"]
    top = CENTER["screw_height"] - 0.006
    prism(f"{name} alloy shell", outer, 0.905, base - 0.024, shop.materials["body"])
    panel = prism(
        f"{name} insulated bed",
        inner,
        base - 0.026,
        base - 0.006,
        shop.materials["tan"],
    )
    mesh_ring(f"{name} rolled rim", outer, inner, top, shop.materials["body"])
    for suffix, path in (("outer", outer), ("inner", inner)):
        for i, (a, b) in enumerate(zip(path, (*path[1:], path[0]), strict=True)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            strip = shop.box(
                f"{name} {suffix} vertical seal {i}",
                ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (top + 0.93) / 2),
                (hypot(dx, dy) + 0.006, 0.011, top - 0.93),
                "dark",
                0,
            )
            strip.rotation_euler.z = atan2(dy, dx)

    left, right, lower, upper = PAD[kit]
    pad = shop.box(
        f"{name} copper terminal",
        offset(center, (left + right) // 2, (lower + upper) // 2, sign, base - 0.003),
        ((right - left) / 1000, (upper - lower) / 1000, 0.006),
        "copper",
        0,
    )
    if opened:
        for i, uv in enumerate(
            ((left, lower), (right, lower), (right, upper), (left, upper))
        ):
            shop.mark(f"{name}:pad{i}", offset(center, *uv, sign, base), pad)
        shop.mark(f"{name}:bed", offset(center, 0, 0, sign, base - 0.006), panel)
    else:
        prism(
            f"{name} sealed lid", leaf, top - 0.023, top - 0.007, shop.materials["lid"]
        )
        for v in (-130, 130):
            shop.box(
                f"{name} stiffening rib",
                offset(center, -35, v, sign, top - 0.004),
                (0.74, 0.016, 0.012),
                "lid",
                0.002,
            )
        shop.hidden_pads[name] = offset(
            center, (left + right) // 2, (lower + upper) // 2, sign, base
        )

    for i, uv in enumerate(RIM_SCREWS):
        point = offset(center, *uv, sign, CENTER["screw_height"])
        screw = shop.bolt(
            f"{name} hex rim screw {i}",
            (point[0], point[1], point[2] - 0.003),
            0.014,
            0.006,
            "alloy",
        )
        screw.data.polygons[0].use_smooth = False
        screw.data.materials.clear()
        screw.data.materials.append(shop.materials["dark"])
        shop.mark(f"{name}:screw{i}", point, screw)

    keypoint = offset(center, 549, 0, sign, top + 0.023)
    brass = shop.box(
        f"{name} brass end key",
        (keypoint[0], keypoint[1], keypoint[2] - 0.013),
        (0.043, 0.095, 0.026),
        "brass",
    )
    shop.mark(f"{name}:key", keypoint, brass)
    for v in (-30, 30):
        point = offset(center, 549, v, sign, top + 0.024)
        shop.bolt(f"{name} end key pin", point, 0.007, 0.008, "dark")


def label(shop: Shop, text: str, position: Point, size: float = 0.054) -> Object:
    curve = bpy.data.curves.new(f"Stencil {text}", type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = 0.0007
    obj = bpy.data.objects.new(f"Stencil {text}", curve)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.data.materials.append(shop.materials["ink"])
    return obj


def badge(shop: Shop, tag: str, center: Point, long_y: bool = False) -> None:
    x, y, z = center
    if tag in {"ivory", "plum"}:
        dolly_badge(shop, tag, center, long_y)
        return
    plate = shop.box(
        f"{tag} identity plaque", (x, y, z), (0.214, 0.182, 0.025), tag, 0.013
    )
    top = z + 0.013
    shop.mark(f"badge:{tag}", (x, y + 0.06, top), plate)
    for dx in (-0.086, 0.086):
        shop.bolt(f"{tag} plaque stud", (x + dx, y, top), 0.009, 0.008, "alloy")
    paint = "chalk" if tag == "navy" else "dark"
    mark = shop.materials[paint]
    if tag == "orange":
        prism(
            "Triangle badge relief",
            [(x - 0.052, y - 0.041), (x + 0.052, y - 0.041), (x, y + 0.051)],
            top,
            top + 0.006,
            mark,
        )
    elif tag == "navy":
        prism(
            "Diamond badge inlay",
            [(x - 0.046, y), (x, y - 0.054), (x + 0.046, y), (x, y + 0.054)],
            top,
            top + 0.006,
            mark,
        )
    elif tag == "yellow":
        for w, h in ((0.024, 0.092), (0.092, 0.024)):
            shop.box("Cross badge stroke", (x, y, top + 0.002), (w, h, 0.006), paint, 0)
    else:
        for dx in (-0.026, 0.026):
            shop.box(
                "Parallel badge stroke",
                (x + dx, y, top + 0.004),
                (0.023, 0.095, 0.008),
                paint,
                0.001,
            )


def dolly_badge(shop: Shop, tag: str, center: Point, long_y: bool) -> None:
    x, y, z = center
    top = z + 0.013
    plate = shop.box(
        "Identical ivory dolly plaque", center, (0.244, 0.230, 0.025), "ivory", 0.010
    )
    shop.mark(f"badge:{tag}", (x, y + 0.102, top), plate)
    shop.bolt("Common dolly ring", (x, y, top + 0.002), 0.039, 0.006, "dark")
    shop.bolt("Common dolly ring inset", (x, y, top + 0.006), 0.021, 0.006, "ivory")

    forward = 0.078 if tag == "ivory" else -0.078
    a, b = (x, y + forward) if long_y else (x + forward, y)
    pin = shop.bolt(
        "Eccentric red index pin", (a, b, top + 0.004), 0.022, 0.011, "red_tile"
    )
    shop.mark(f"index:{tag}", (a, b, top + 0.010), pin)
    ring = shop.bolt("Common plaque center", (x, y, top + 0.010), 0.012, 0.010, "dark")
    shop.mark(f"index-origin:{tag}", (x, y, top + 0.015), ring)


def trolley(
    shop: Shop, name: str, center: XY, long_y: bool, tag: str | None, deck: float
) -> None:
    x, y = center
    length, width = 1.77, 0.94
    dx, dy = (width, length) if long_y else (length, width)
    shop.box(f"{name} deck frame", (x, y, deck - 0.13), (dx, dy, 0.22), "frame", 0.035)
    shop.box(
        f"{name} bed rails",
        (x, y, deck - 0.016),
        (dx - 0.045, dy - 0.045, 0.036),
        "alloy",
        0.015,
    )
    for u in (-0.63, 0.63):
        for v in (-0.38, 0.38):
            a, b = (v, u) if long_y else (u, v)
            wheel = shop.bolt(
                f"{name} floor wheel", (x + a, y + b, 0.108), 0.105, 0.091, "dark"
            )
            wheel.rotation_euler.y = pi / 2
    if tag:
        a, b = (x, y - 0.69) if long_y else (x - 0.74, y)
        badge(shop, tag, (a, b, deck + 0.021), long_y=long_y)
    for v in (-0.32, 0.32):
        dim = (0.055, length - 0.1, 0.045) if long_y else (length - 0.1, 0.055, 0.045)
        a, b = (x + v, y) if long_y else (x, y + v)
        shop.box(f"{name} slide rail", (a, b, deck + 0.031), dim, "dark", 0.004)


def coupling(shop: Shop, center: XY, category: int) -> None:
    x, y = center
    for i, off in enumerate((-0.32, 0.32)):
        shop.box(
            "Continuous mating rail shoe",
            (x, y + off, 0.865),
            (0.344, 0.076, 0.049),
            "alloy",
            0.003,
        )
        channel = shop.box(
            "Engaged transfer receiver",
            (x + 0.075, y + off, 0.851),
            (0.19, 0.166, 0.091),
            "frame",
            0.016,
        )
        top = shop.box(
            "Seated brass coupling pawl",
            (x, y + off, 0.902),
            (0.153, 0.088, 0.047),
            "brass",
            0.009,
        )
        shop.mark(f"coupler:{category}:{i}", (x, y + off, 0.925), top)
        for dx in (-0.086, 0.086):
            shop.bolt(
                "Slide receiver cross pin",
                (x + dx, y + off, 0.893),
                0.018,
                0.019,
                "alloy",
            )
        channel["engaged"] = True
    for dx in (-0.105, 0.105):
        shop.box(
            "Rigid receiver lock bridge",
            (x + dx, y, 0.821),
            (0.051, 0.73, 0.072),
            "dark",
            0.011,
        )


def threshold(shop: Shop, x: float, y: float, pattern: int) -> None:
    plate = shop.box(
        f"Track threshold {pattern}",
        (x, y, 0.072),
        (0.61, 0.22, 0.119),
        "blue_wall",
        0.012,
    )
    shop.mark(f"threshold:{pattern}", (x, y + 0.075, 0.132), plate)
    for n in range(pattern):
        u = x + (n - (pattern - 1) / 2) * 0.095
        bar = shop.box(
            "Raised threshold index bar",
            (u, y, 0.144),
            (0.045, 0.124, 0.027),
            "paper",
            0.005,
        )
        shop.mark(f"bar:{pattern}:{n}", (u, y, 0.1575), bar)


def probe(shop: Shop, choice: str, center: XY, pos: tuple[int, ...], side: int) -> None:
    gx, gy = center
    x, y = gx + pos[0] / 1000, gy + pos[1] / 1000
    remote = gy + side * 0.455
    shop.box(
        f"Probe {choice} threaded adjuster arm",
        (x, (y + remote) / 2, 1.396),
        (0.029, abs(y - remote) + 0.055, 0.033),
        "alloy",
        0.005,
    )
    tip_height = CENTER["tip_height"]
    shop.bolt(
        f"Probe {choice} central rod",
        (x, y, (tip_height + 1.394) / 2),
        0.012,
        1.394 - tip_height,
        "alloy",
    )
    shop.bolt(f"Probe {choice} collar", (x, y, 1.420), 0.034, 0.035, "dark")
    cap = shop.bolt(f"Probe {choice} sighted cap", (x, y, 1.444), 0.020, 0.016, "brass")
    shop.mark(f"probe:{choice}", (x, y, 1.452), cap)
    shop.probes[choice] = (x, y, CENTER["pad_height"])
    z = 1.432
    shop.box(
        f"Probe {choice} nomenclature plate",
        (x + 0.059, y + 0.038, z),
        (0.063, 0.064, 0.020),
        "probe",
        0.003,
    )
    label(shop, choice, (x + 0.059, y + 0.038, z + 0.012))
