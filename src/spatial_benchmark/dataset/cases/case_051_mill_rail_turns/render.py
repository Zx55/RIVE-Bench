"""Photograph real guide walls, survey bars and bench at true nadir in CPU Cycles."""

from math import cos, hypot, sin, tau
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import DATA, resolve
from .layout import P, ROLES, state_for

XY = tuple[float, float]
Mats = dict[str, Material]
WALL_THICKNESS = 0.218
WALL_TOP = 0.185
STRIPE_WIDTH = 0.019


def material(name: str, color: P, variation: float) -> Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    p = n.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = 0.85
    p.inputs["Specular IOR Level"].default_value = 0.16
    if variation:
        noise = n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.5
        noise.inputs["Detail"].default_value = 5
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(v * (1 - variation) for v in color), 1)
        ramp.color_ramp.elements[1].color = (*(v * (1 + variation) for v in color), 1)
        m.node_tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        m.node_tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
    return m


def palette() -> Mats:
    colors = {
        "yard": ((0.24, 0.255, 0.236), 0.26),
        "grout": ((0.114, 0.126, 0.115), 0.2),
        "wall": ((0.58, 0.365, 0.143), 0.29),
        "bevel": ((0.65, 0.46, 0.192), 0.09),
        "offcut": ((0.402, 0.381, 0.325), 0.14),
        "brace": ((0.212, 0.148, 0.086), 0.18),
        "bench": ((0.351, 0.243, 0.127), 0.26),
        "datum": ((0.8, 0.61, 0.22), 0.06),
        "track": ((0.204, 0.302, 0.275), 0.23),
        "line": ((0.68, 0.69, 0.55), 0.09),
        "index": ((0.07, 0.104, 0.100), 0.07),
        "plate": ((0.54, 0.56, 0.444), 0.07),
        "pin": ((0.58, 0.113, 0.050), 0.0),
        "rail": ((0.27, 0.052, 0.037), 0.13),
        "cap": ((0.86, 0.56, 0.107), 0),
        "steel": ((0.16, 0.195, 0.177), 0.19),
    }
    return {k: material(k, *v) for k, v in colors.items()}


def unlit_to_others(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    obj.visible_shadow = False
    return obj


def polygon(
    name: str, base: list[XY], z: float, m: Material, height: float = 0
) -> Object:
    vertices = [(*p, z) for p in base]
    faces = [tuple(range(len(vertices)))]
    if height:
        n = len(vertices)
        vertices += [(*p, z + height) for p in base]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    mesh.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return unlit_to_others(obj)


def box(
    name: str,
    extent: tuple[float, float, float, float],
    z: float,
    height: float,
    m: Material,
    bevel: float = 0,
) -> Object:
    x, y, X, Y = extent
    return cube(
        name,
        ((x + X) / 2, (y + Y) / 2, z + height / 2),
        (X - x, Y - y, height),
        m,
        bevel,
    )


def rectangle(a: float, b: float, c: float, d: float) -> list[XY]:
    return [(a, b), (c, b), (c, d), (a, d)]


def dot(name: str, p: XY, z: float, r: float, mat: Material) -> None:
    polygon(
        name,
        [
            (p[0] + r * cos(tau * i / 32), p[1] + r * sin(tau * i / 32))
            for i in range(32)
        ],
        z,
        mat,
    )


def text(
    name: str, caption: str, point: P, size: float, rotation: float, mat: Material
) -> None:
    data = bpy.data.curves.new(name, "FONT")
    data.body = caption
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    obj.location = point
    obj.rotation_euler[2] = rotation
    bpy.context.collection.objects.link(obj)
    unlit_to_others(obj)


def light(role: int) -> None:
    height = 5 if role < 3 else 11
    for p, target, size, energy in [
        ((-2, -5, height), (-1, -1, 0), 4.5, 1050),
        ((4, 1, height + 1), (-2, -1, 0), 8, 1250),
    ]:
        lamp = area(p, size, energy)
        lamp.rotation_euler = (
            (Vector(target) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def yard(m: Mats) -> None:
    box("Mill courtyard slab", (-8.4, -8.5, 4.6, 4.2), -0.2, 0.199, m["yard"])
    for k in range(-16, 9):
        x = k * 0.5
        polygon(
            "Courtyard square pitch longitudinal joint",
            rectangle(x - 0.005, -8.3, x + 0.005, 4.2),
            0.0005,
            m["grout"],
        )
    for k in range(-16, 9):
        y = k * 0.5
        polygon(
            "Courtyard square pitch cross joint",
            rectangle(-8.3, y - 0.005, 4.5, y + 0.005),
            0.0006,
            m["grout"],
        )


def bench(m: Mats, rail: Record, dressed: bool) -> Record:
    yard(m)
    for x in (-2.35, 2.53):
        box(
            "Heavy timber bench post",
            (x - 0.16, -0.385, x + 0.16, 0.468),
            0.0,
            0.74,
            m["brace"],
            0.032,
        )
    for i, (y, Y) in enumerate(
        (
            (-0.390, -0.216),
            (-0.211, -0.041),
            (-0.036, 0.133),
            (0.138, 0.306),
            (0.311, 0.488),
        )
    ):
        box(
            f"Bench surface board {i + 1}",
            (-2.70, y, 3.025, Y),
            0.74,
            0.086,
            m["bench"],
            0.009,
        )
    box(
        "Survey rule weathered slot",
        (-2.666, -0.284, 2.988, -0.122),
        0.828,
        0.009,
        m["index"],
        0.002,
    )
    polygon(
        "Bench matching gold witness stripe",
        rectangle(-0.026, -0.384, 0.026, 0.481),
        0.8375,
        m["datum"],
    )
    for y in (-0.31, 0.173, 0.376):
        dot("Permanent gold bench registration rivet", (0, y), 0.839, 0.011, m["cap"])
    polygon(
        "Rule face covers gold strip",
        rectangle(-2.67, -0.274, 2.987, -0.124),
        0.840,
        m["index"],
    )
    markers = []
    for i in range(-13, 15):
        x = i * 0.20
        polygon(
            "Incised transverse metric tick",
            rectangle(x - 0.0016, -0.223 if i % 5 == 0 else -0.196, x + 0.0016, -0.135),
            0.841,
            m["line"],
        )
        if i % 5 == 0:
            text(
                "Bench metric distance",
                str(i // 5),
                (x, -0.250, 0.842),
                0.046,
                0,
                m["line"],
            )
        markers.append([x, -0.16, 0.841])
    text("Metric scale unit", "m", (0.234, -0.248, 0.842), 0.042, 0, m["line"])

    for x in (-1.27, 1.24):
        box(
            "V-rest for solid rail",
            (x - 0.034, -0.075, x + 0.034, 0.078),
            0.827,
            0.053,
            m["steel"],
            0.004,
        )
    x, X, r = rail["left"], rail["right"], rail["radius"]
    z = 0.896
    body = cube(
        "Straight mill rail with square-cut ends",
        ((x + X) / 2, 0, z),
        (X - x, 2 * r, 2 * r),
        m["rail"],
        0,
    )
    unlit_to_others(body)
    for p, q in [(x, x + 0.027), (X - 0.027, X)]:
        polygon(
            "Gold cap witness stripe", rectangle(p, -r, q, r), z + r + 0.0004, m["cap"]
        )
    # Ground shadows and unrelated tools are well outside both end survey regions.
    if dressed:
        for u, v in [(-2.13, 0.62), (2.67, 0.68)]:
            box(
                "Small off-bench timber brace",
                (u - 0.2, v - 0.09, u + 0.21, v + 0.09),
                0,
                0.052,
                m["brace"],
                0.012,
            )
        box(
            "Folded canvas tool wrap",
            (-2.48, -0.69, -2.10, -0.48),
            0.01,
            0.055,
            m["offcut"],
            0.03,
        )
    bpy.context.view_layer.update()
    world_vertices = [body.matrix_world @ pt.co for pt in body.data.vertices]
    exact_bounds = [
        [min(v[i] for v in world_vertices), max(v[i] for v in world_vertices)]
        for i in range(3)
    ]
    return {
        "rail": rail,
        "rail_bounds_m": exact_bounds,
        "rail_axis": [[x, 0, z], [X, 0, z]],
        "bench_ticks": markers,
        "gold_datum": [0, 0.173, 0.839],
    }


def turn(m: Mats, guide: Record, letter: str, angle: float, dressed: bool) -> Record:
    yard(m)
    a, b = guide["widths"]
    c = guide["clip"]
    M = DATA["guide_length"]
    if c:
        bed = [(a, -M), (a, b), (-M, b), (-M, 0), (-c, 0), (0, -c), (0, -M)]
    else:
        bed = [(a, -M), (a, b), (-M, b), (-M, 0), (0, 0), (0, -M)]
    polygon(
        "Thin gray-green coating defines only the clear lane", bed, 0.0023, m["track"]
    )
    outer = [(a, -M), (a, b), (-M, b)]
    inner = [(-M, 0), (-c, 0), (0, -c), (0, -M)] if c else [(-M, 0), (0, 0), (0, -M)]

    def wall(p: XY, q: XY) -> None:
        x, y = p
        X, Y = q
        distance = hypot(X - x, Y - y)
        nx, ny = (Y - y) / distance, (x - X) / distance

        def shore(step: float, u: float) -> XY:
            return x + (X - x) * step + nx * u, y + (Y - y) * step + ny * u

        wood = [p, q, shore(1, WALL_THICKNESS), shore(0, WALL_THICKNESS)]
        polygon("Solid timber guide wall", wood, 0.003, m["wall"], WALL_TOP)
        stripe = [p, q, shore(1, STRIPE_WIDTH), shore(0, STRIPE_WIDTH)]
        polygon(
            "Ivory witness along true lane face", stripe, WALL_TOP + 0.0038, m["line"]
        )
        for j in range(1, int(distance / 0.50) + 1):
            dot(
                "Timber flange fixing",
                shore(j * 0.5 / distance, 0.145),
                WALL_TOP + 0.004,
                0.017,
                m["steel"],
            )

    polygon(
        "Square outer closed corner mitre",
        rectangle(a, b, a + WALL_THICKNESS, b + WALL_THICKNESS),
        0.003,
        m["wall"],
        WALL_TOP,
    )
    for edge in (outer, inner):
        for p, q in zip(edge, edge[1:]):
            wall(p, q)
    seam = WALL_THICKNESS * 0.58
    if c:
        for x, y in [(-c, 0), (0, -c)]:
            polygon(
                "Closed plated inner mitre",
                [(x, y), (x - seam, y), (x - seam, y - seam), (x, y - seam)],
                0.003,
                m["wall"],
                WALL_TOP,
            )

    for u in (-5.78, -4.92):
        polygon(
            "Flush mouth measuring paint",
            rectangle(u - 0.009, 0.015, u + 0.009, b - 0.019),
            0.0035,
            m["line"],
        )
        for i in range(1, int(b / 0.1) + 1):
            p = i * 0.10
            if p < b - 0.019:
                polygon(
                    "Mouth rule cross-mark",
                    rectangle(u - 0.045, p - 0.005, u + 0.045, p + 0.005),
                    0.0036,
                    m["line"],
                )
    for v in (-5.78, -4.92):
        polygon(
            "Flush mouth measuring paint",
            rectangle(0.015, v - 0.009, a - 0.019, v + 0.009),
            0.0035,
            m["line"],
        )
        for i in range(1, int(a / 0.1) + 1):
            p = i * 0.10
            if p < a - 0.019:
                polygon(
                    "Mouth rule cross-mark",
                    rectangle(p - 0.005, v - 0.045, p + 0.005, v + 0.045),
                    0.0036,
                    m["line"],
                )

    measure = [(-6.02, -3.06), (-4.02, -3.06)]
    box(
        "Two-metre iron standard",
        (-6.09, -3.16, -3.94, -2.96),
        0.005,
        0.026,
        m["plate"],
        0.018,
    )
    polygon(
        "Two-metre ruled rod axis",
        rectangle(-6.02, -3.067, -4.02, -3.053),
        0.032,
        m["steel"],
    )
    for p in measure:
        dot("Two-metre exact painted cap center", p, 0.034, 0.052, m["pin"])
    text(
        "Unit plate on two-metre standard",
        "2 m",
        (-5.02, -3.275, 0.043),
        0.190,
        angle,
        m["index"],
    )
    box(
        "Baked enamel lane identifier",
        (-4.245, -2.285, -3.595, -1.655),
        0.025,
        0.045,
        m["index"],
        0.035,
    )
    text(
        "Letter on mill lane plaque",
        letter,
        (-3.92, -1.97, 0.076),
        0.46,
        angle,
        m["line"],
    )

    if dressed:
        for i, (x, y) in enumerate([(-5.76, -4.69), (-5.75, -5.62), (-4.79, -5.47)]):
            box(
                f"Stored limestone mill repair block {i + 1}",
                (x - 0.49, y - 0.275, x + 0.49, y + 0.275),
                0,
                0.16,
                m["offcut"],
                0.038,
            )
        for x in (-2.48, -1.830):
            box(
                "Stored seasoned timber",
                (x - 0.146, -4.29, x + 0.156, -2.185),
                0,
                0.120,
                m["brace"],
                0.027,
            )
        for x, y in [(-6.64, -0.97), (-6.71, -1.77), (-4.68, -4.66)]:
            box(
                "Small repair block pallet",
                (x - 0.20, y - 0.20, x + 0.21, y + 0.205),
                0,
                0.09,
                m["bench"],
                0.015,
            )
    return {
        "letter": letter,
        "widths": guide["widths"],
        "clip": c,
        "guide_length": M,
        "edges_outer": outer,
        "edges_inner": inner,
        "scale_meter_points": [[*p, 0.034] for p in measure],
        "guides_top_m": WALL_TOP,
        "rail_plane_m": 0.097,
        "nominal_obstacle_wall_face": "unbeveled straight edge",
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    rows = {}
    if layout != DATA:
        raise ValueError("Fixture layout drifted.")

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        f = ROLES[role]
        native = 1 if request.stage != "prototype" else 0.67
        s = g.scene()
        g.configure_render(
            s,
            round(f.width * native),
            round(f.height * native),
            preset.threads,
            preset.samples,
        )
        s.view_settings.look = "AgX - Medium High Contrast"
        s.view_settings.exposure = 0.12
        s.cycles.max_bounces = 3
        sky = s.world.node_tree
        if sky is None:
            s.world.use_nodes = True
            sky = s.world.node_tree
        sky.nodes.get("Background").inputs["Color"].default_value = (
            0.41,
            0.38,
            0.34,
            1,
        )
        sky.nodes.get("Background").inputs["Strength"].default_value = 0.68
        rail, lanes = resolve(state)
        mats = palette()
        light(role)
        dressed = request.extra_clutter or preset.background_clutter
        if role < 3:
            parts = bench(mats, rail, dressed)
        else:
            letter = "ABCD"[role - 3]
            parts = turn(mats, lanes[letter], letter, f.angle, dressed)
        c = g.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.rotation_euler = (0, 0, f.angle)
        c.data.type = "ORTHO"
        c.data.sensor_fit = "HORIZONTAL"
        c.data.ortho_scale = f.span
        rows[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": parts,
        }
        return s

    def inspect(s: Scene, c: Object, capture: Capture) -> Record:
        row = rows[(capture.variant, capture.view.id)]
        parts = row["parts"]
        role = row["role"]
        w, h = s.render.resolution_x, s.render.resolution_y
        bpy.context.view_layer.update()

        def pix(p: P) -> list[float]:
            v = world_to_camera_view(s, c, Vector(p))
            return [round(v.x * w, 5), round((1 - v.y) * h, 5)]

        if role < 3:
            marks = {
                "rail_tips": [pix(p) for p in parts["rail_axis"]],
                "ticks": [pix(p) for p in parts["bench_ticks"]],
                "gold_zero": pix(parts["gold_datum"]),
            }
        else:
            marks = {
                key: [pix((*p, WALL_TOP)) for p in parts[key]]
                for key in ("edges_outer", "edges_inner")
            }
            marks["scale"] = list(map(pix, parts["scale_meter_points"]))
        return row | {
            "marks": marks,
            "camera_type": c.data.type,
            "native_size": [w, h],
            "device": s.cycles.device,
        }

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "findings": row.findings,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
