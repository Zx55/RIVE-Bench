"""Materials and physically joined planar instruments."""

from collections.abc import Sequence
from math import cos, sin, tau

import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender.objects import cube

from .layout import P3

Mats = dict[str, Material]
P2 = tuple[float, float]


def shade(name: str, rgb: P3, grain: float = 0, metallic: float = 0) -> Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    p = nd.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = 0.73
    p.inputs["Specular IOR Level"].default_value = 0.17
    if grain:
        n = nd.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 10
        n.inputs["Detail"].default_value = 4
        c = nd.new("ShaderNodeTexCoord")
        rc = nd.new("ShaderNodeValToRGB")
        for k, v in zip((-1, 1), rc.color_ramp.elements, strict=True):
            v.color = (*(x * (1 + k * grain) for x in rgb), 1)
        m.node_tree.links.new(c.outputs["Object"], n.inputs["Vector"])
        m.node_tree.links.new(n.outputs["Fac"], rc.inputs["Fac"])
        m.node_tree.links.new(rc.outputs["Color"], p.inputs["Base Color"])
    return m


def palette() -> Mats:
    rows = {
        "slate": ((0.067, 0.116, 0.103), 0.19, 0.02),
        "black": ((0.011, 0.026, 0.022), 0.07, 0),
        "wood": ((0.218, 0.127, 0.063), 0.35, 0),
        "stone": ((0.335, 0.326, 0.246), 0.35, 0),
        "mortar": ((0.141, 0.169, 0.144), 0.26, 0),
        "metal": ((0.40, 0.435, 0.351), 0.22, 0.29),
        "gold": ((0.65, 0.364, 0.091), 0.12, 0.25),
        "bronze": ((0.305, 0.179, 0.069), 0.19, 0.23),
        "teal": ((0.174, 0.451, 0.372), 0.12, 0.20),
        "red": ((0.72, 0.043, 0.027), 0.07, 0),
        "ivory": ((0.84, 0.752, 0.563), 0, 0.02),
        "A": ((0.49, 0.150, 0.054), 0.11, 0),
        "B": ((0.083, 0.376, 0.273), 0.12, 0),
        "C": ((0.267, 0.176, 0.371), 0.14, 0),
        "D": ((0.422, 0.091, 0.074), 0.12, 0),
        "triangle": ((0.035, 0.234, 0.212), 0.11, 0),
        "square": ((0.065, 0.091, 0.290), 0.10, 0),
        "glass": ((0.144, 0.218, 0.189), 0.07, 0.06),
    }
    m = {name: shade(name, *arg) for name, arg in rows.items()}
    lum = bpy.data.materials.new(
        "Painted red seam seen under calibrated inspection illumination"
    )
    lum.use_nodes = True
    nodes = lum.node_tree.nodes
    nodes.clear()
    e = nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.43, 0.035, 0.015, 1)
    e.inputs["Strength"].default_value = 0.91
    dest = nodes.new("ShaderNodeOutputMaterial")
    lum.node_tree.links.new(e.outputs["Emission"], dest.inputs["Surface"])
    m["illuminated_seam"] = lum
    return m


def block(name: str, a: P3, b: P3, m: Material, radius: float = 0.012) -> Object:
    c = tuple((u + v) / 2 for u, v in zip(a, b, strict=True))
    dims = tuple(v - u for u, v in zip(a, b, strict=True))
    return cube(name, c, dims, m, radius)


def geom(
    name: str, pts: Sequence[Sequence[float]], faces: list[tuple[int, ...]], m: Material
) -> Object:
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return obj


def poly(name: str, out: Sequence[P2], lo: float, hi: float, m: Material) -> Object:
    i = len(out)
    pts = [(x, y, z) for z in (lo, hi) for x, y in out]
    faces = [tuple(range(i - 1, -1, -1)), tuple(range(i, 2 * i))]
    faces.extend((j, (j + 1) % i, (j + 1) % i + i, j + i) for j in range(i))
    return geom(name, pts, faces, m)


def ring_points(x: float, y: float, r: float, divisions: int = 96) -> list[P2]:
    return [
        (x + r * cos(j * tau / divisions), y + r * sin(j * tau / divisions))
        for j in range(divisions)
    ]


def disk(
    name: str,
    x: float,
    y: float,
    r: float,
    lo: float,
    hi: float,
    m: Material,
    divisions: int = 96,
) -> Object:
    return poly(name, ring_points(x, y, r, divisions), lo, hi, m)


def ring(
    name: str,
    x: float,
    y: float,
    r: float,
    R: float,
    z: float,
    m: Material,
    divisions: int = 96,
) -> Object:
    pts = [(a, b, z) for c in (r, R) for a, b in ring_points(x, y, c, divisions)]
    faces = [
        (k, (k + 1) % divisions, (k + 1) % divisions + divisions, k + divisions)
        for k in range(divisions)
    ]
    return geom(name, pts, faces, m)


def text(word: str, x: float, y: float, z: float, size: float, mat: Material) -> None:
    ft = bpy.data.curves.new("Raised calibration engraving", "FONT")
    ft.body, ft.size = word, size
    ft.align_x = ft.align_y = "CENTER"
    obj = bpy.data.objects.new(f"Actual engraving {word}", ft)
    obj.location = (x, y, z)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)


def mute_secondary(obj: Object) -> None:
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    obj.visible_volume_scatter = False
    obj.visible_transmission = False


def ruler(x: float, y: float, z: float, total: float, steps: int, m: Mats) -> dict:
    block(
        "Rigid calibrated ruler",
        (x - 0.14, y - 0.104, z - 0.035),
        (x + total + 0.14, y + 0.079, z),
        m["black"],
        0.012,
    )
    ticks = []
    for k in range(steps + 1):
        a = x + total * k / steps
        size = 0.010 if k in (0, steps) else 0.005
        block(
            "Fixed metric scale index",
            (a - size, y - 0.007, z),
            (a + size, y + 0.059, z + 0.002),
            m["ivory"],
            0,
        )
        ticks.append([a, y + 0.034, z + 0.0024])
    text("0", x, y - 0.048, z + 0.003, 0.045, m["ivory"])
    text(f"{total:.2f} m", x + total, y - 0.05, z + 0.003, 0.045, m["ivory"])
    return {"ticks": ticks, "length_m": total}


def tiled(bounds: tuple[float, float, float, float], m: Mats, z: float = 0) -> None:
    x, y, X, Y = bounds
    block(
        "Paving grout bed",
        (x - 0.5, y - 0.5, z - 0.24),
        (X + 0.5, Y + 0.5, z - 0.021),
        m["mortar"],
        0.012,
    )
    for i in range(round((X - x) * 2)):
        for j in range(round((Y - y) * 2)):
            a, b = x + i * 0.5, y + j * 0.5
            block(
                "Natural cut concrete paver",
                (a + 0.004, b + 0.004, z - 0.038),
                (a + 0.496, b + 0.496, z),
                m["stone"],
                0.004,
            )
