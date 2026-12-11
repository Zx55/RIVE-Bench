"""CPU Cycles surveys of watertight metal sheets and their seated header."""

from collections import deque
from itertools import product
from math import cos, sin, tau
from pathlib import Path

import bmesh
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

from .geometry import DATA, seated, survey_rear, translated
from .layout import BAYS, CAMERAS, P, UNIT, state_for, xyz

Bounds = tuple[float, float, float, float]
Mats = dict[str, Material]
THICK = 0.039
TAG_Y = {"front": -0.413, "rear": -1.024}
KEY_HOLES = {"front": (0.44,), "rear": (0.24, 0.68)}
UPPER = {"front": -0.77, "rear": -1.30}


def material(name: str, c: P, noise: float, metallic: float = 0) -> Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    p = nd.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = 0.84
    p.inputs["Specular IOR Level"].default_value = 0.16
    p.inputs["Metallic"].default_value = metallic
    if noise:
        noise_node = nd.new("ShaderNodeTexNoise")
        noise_node.inputs["Scale"].default_value = 6.6
        noise_node.inputs["Detail"].default_value = 4
        coord = nd.new("ShaderNodeTexCoord")
        m.node_tree.links.new(coord.outputs["Object"], noise_node.inputs["Vector"])
        ramp = nd.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(v * (1 - noise) for v in c), 1)
        ramp.color_ramp.elements[1].color = (*(v * (1 + noise) for v in c), 1)
        m.node_tree.links.new(noise_node.outputs["Fac"], ramp.inputs[0])
        m.node_tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
    return m


def palette() -> Mats:
    t = {
        "front": ((0.28, 0.135, 0.059), 0.43, 0.22),
        "rear": ((0.041, 0.123, 0.085), 0.39, 0.17),
        "board": ((0.47, 0.465, 0.34), 0.18, 0),
        "yard": ((0.14, 0.17, 0.144), 0.28, 0),
        "wood": ((0.212, 0.127, 0.065), 0.38, 0),
        "jig": ((0.063, 0.115, 0.083), 0.14, 0.27),
        "mat": ((0.105, 0.168, 0.132), 0.16, 0),
        "dark": ((0.018, 0.031, 0.024), 0, 0),
        "rim": ((0.48, 0.51, 0.389), 0.15, 0.12),
        "letter": ((0.71, 0.695, 0.51), 0, 0),
        "brass": ((0.49, 0.295, 0.122), 0.13, 0.21),
        "film": ((0.257, 0.329, 0.251), 0.06, 0),
        "line": ((0.37, 0.431, 0.317), 0, 0),
        "ring": ((0.79, 0.17, 0.034), 0, 0),
        "glass": ((0.15, 0.216, 0.169), 0.18, 0),
    }
    return {k: material(k, *v) for k, v in t.items()}


def primary(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    obj.visible_shadow = False
    return obj


def mesh(name: str, pts: list[P], faces: list[tuple[int, ...]], m: Material) -> Object:
    data = bpy.data.meshes.new(name)
    data.from_pydata([xyz(v) for v in pts], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return primary(obj)


def quad(name: str, b: Bounds, z: float, m: Material) -> None:
    a, c, d, e = b
    mesh(name, [(a, e, z), (d, e, z), (d, c, z), (a, c, z)], [(0, 1, 2, 3)], m)


def slab(
    name: str, b: Bounds, lo: float, hi: float, m: Material, rounding: float = 0
) -> Object:
    x, y, X, Y = b
    return cube(
        name,
        xyz(((x + X) / 2, (y + Y) / 2, (lo + hi) / 2)),
        ((X - x) * UNIT, (Y - y) * UNIT, (hi - lo) * UNIT),
        m,
        rounding * UNIT,
    )


def annulus(
    name: str, x: float, y: float, z: float, inside: float, outside: float, m: Material
) -> None:
    n = 52
    pts = [
        (x + r * cos(tau * i / n), y + r * sin(tau * i / n), z)
        for r in (inside, outside)
        for i in range(n)
    ]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh(name, pts, faces, m)


def disc(name: str, x: float, y: float, z: float, r: float, m: Material) -> None:
    p = [(x + r * cos(tau * i / 36), y + r * sin(tau * i / 36), z) for i in range(36)]
    mesh(name, p, [tuple(range(36))], m)


def text(
    name: str, caption: str, x: float, y: float, z: float, size: float, m: Material
) -> None:
    data = bpy.data.curves.new(name, "FONT")
    data.body = caption
    data.size = size * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(name, data)
    obj.location = xyz((x, y, z))
    data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    primary(obj)


def has(b: Bounds, x: float, y: float) -> bool:
    return b[0] < x < b[2] and b[1] < y < b[3]


def cutouts(
    patches: dict[str, set[tuple[int, int]]],
    positions: dict[str, tuple[int, int]] = BAYS,
) -> list[Bounds]:
    a, w = DATA["square_half_span_grid"], DATA["link_half_width_grid"]
    windows = []
    for k, cells in patches.items():
        ox, oy = positions[k]
        for i, j in sorted(cells):
            x, y = ox + i + 0.5, oy + j + 0.5
            windows.append((x - a, y - a, x + a, y + a))
            if (i + 1, j) in cells:
                windows.append((x, y - w, x + 1, y + w))
            if (i, j + 1) in cells:
                windows.append((x - w, y, x + w, y + 1))
    return windows


def key_x(part: str, flip: bool) -> list[float]:
    return [11 - x if flip else x for x in KEY_HOLES[part]]


def sheet(
    part: str,
    patches: dict[str, set[tuple[int, int]]],
    z: float,
    flip: bool,
    m: Mats,
    *,
    slide: bool = False,
    installed: bool = False,
) -> Record:
    repeated = part == "rear"
    dy = -6 if slide else 0
    top = UPPER[part] + dy
    outer = (-0.36, top, 11.36, (17.35 if repeated else 11.35) + dy)
    tongue = (5.17, top - 0.39, 5.83, top + 0.031)
    holes = cutouts(patches, {k: (x, y + dy) for k, (x, y) in BAYS.items()})
    ty = TAG_Y[part] + dy
    loose_keys = key_x(part, flip)
    holes += [(x - 0.102, ty - 0.10, x + 0.102, ty + 0.10) for x in loose_keys]
    outline = [outer, tongue]
    extras = []
    if repeated:
        holes += cutouts(
            {k: patches[k] for k in "AB"}, {"A": (0, 12 + dy), "B": (6, 12 + dy)}
        )
        outboard = [12.04, 11.60] if flip else [-1.04, -0.60]
        x0, x1 = (11.25, 12.22) if flip else (-1.22, -0.25)
        for row_y in (ty, ty + 6):
            outline.append((x0, row_y - 0.23, x1, row_y + 0.23))
            extras.extend((x, row_y) for x in outboard)
            holes.extend(
                (x - 0.102, row_y - 0.10, x + 0.102, row_y + 0.10) for x in outboard
            )
    sx = sorted(
        {
            float(round(a, 7))
            for bounds in [*outline, *holes]
            for a in (bounds[0], bounds[2])
        }
    )
    sy = sorted(
        {
            float(round(a, 7))
            for bounds in [*outline, *holes]
            for a in (bounds[1], bounds[3])
        }
    )
    stock = set()
    for i, j in product(range(len(sx) - 1), range(len(sy) - 1)):
        x, y = (sx[i] + sx[i + 1]) / 2, (sy[j] + sy[j + 1]) / 2
        if any(has(bounds, x, y) for bounds in outline) and not any(
            has(bounds, x, y) for bounds in holes
        ):
            stock.add((i, j))
    if not stock:
        raise ValueError("No physical grille stock.")
    reached = {next(iter(stock))}
    track = deque(reached)
    while track:
        i, j = track.popleft()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q in stock and q not in reached:
                reached.add(q)
                track.append(q)
    if reached != stock:
        raise ValueError(
            "An opaque island lacks a physical bridge to the grille frame."
        )

    pts = []
    indices = {}
    faces = []
    around = [
        ((-1, 0), (0, 4, 7, 3)),
        ((1, 0), (1, 2, 6, 5)),
        ((0, -1), (0, 1, 5, 4)),
        ((0, 1), (3, 7, 6, 2)),
    ]
    for i, j in sorted(stock):
        x, X, y, Y = sx[i], sx[i + 1], sy[j], sy[j + 1]
        p = [
            (x, y, z),
            (X, y, z),
            (X, Y, z),
            (x, Y, z),
            (x, y, z + THICK),
            (X, y, z + THICK),
            (X, Y, z + THICK),
            (x, Y, z + THICK),
        ]
        wanted = [(0, 3, 2, 1), (4, 5, 6, 7)] + [
            f for (a, b), f in around if (i + a, j + b) not in stock
        ]
        for f in wanted:
            for n in f:
                if p[n] not in indices:
                    indices[p[n]] = len(pts)
                    pts.append(p[n])
            # The world chart reverses y.
            faces.append(tuple(indices[p[n]] for n in reversed(f)))
    obj = mesh(f"Manifold {part} steel screen", pts, faces, m[part])
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    good = all(e.is_manifold for e in bm.edges)
    volume = bm.calc_volume(signed=True)
    bm.free()
    if not good or volume <= 0:
        raise ValueError("Grille extrusion must be a positively oriented manifold.")
    layer = z + THICK + 0.002
    for x in loose_keys:
        annulus("Key-hole brass ferrule", x, ty, layer, 0.095, 0.145, m["brass"])
    for x, y in extras:
        annulus("Row tab brass ferrule", x, y, layer, 0.095, 0.145, m["brass"])
    for x in (-0.14, 11.14):
        for y in (top + 0.135, 2.72, 5.51, 8.10, 11.17):
            disc("Flush steel fastening witness", x, y, layer, 0.055, m["rim"])
    quad(
        "Upper-only tongue witness",
        (5.235, top - 0.32, 5.765, top - 0.060),
        layer,
        m["rim"],
    )
    return {
        "plate": part,
        "solid_connected": reached == stock,
        "watertight": good,
        "signed_volume_m3": volume,
        "vertex_count": len(pts),
        "z_surfaces": [z, z + THICK],
        "outline": [list(b) for b in outline],
        "through_keys": (
            [[x, y, layer] for x, y in extras if abs(y - TAG_Y[part]) < 0.01]
            if repeated and installed
            else [[x, ty, layer] for x in loose_keys]
        ),
        "mask": {k: [list(v) for v in sorted(q)] for k, q in patches.items()},
        "tongue": [5.5, top - 0.19, layer],
        "translation_rows": int(slide),
    }


def badge(name: str, x: float, y: float, z: float, m: Mats) -> None:
    slab(
        "Fixed lettered setting-trim plate",
        (x - 0.38, y - 0.175, x + 0.38, y + 0.175),
        z,
        z + 0.028,
        m["jig"],
        0.025,
    )
    text("Cast transom bay letter", name, x, y, z + 0.031, 0.26, m["letter"])


def lines(ox: float, oy: float, z: float, m: Mats) -> None:
    for i in range(6):
        for y in (oy - 0.105, oy + 5.035):
            x = ox + i
            quad(
                "Physical notch continuation on outer chart trim",
                (x - 0.009, y - 0.073, x + 0.009, y + 0.073),
                z,
                m["rim"],
            )
        for x in (ox - 0.111, ox + 5.031):
            y = oy + i
            quad(
                "Physical perpendicular bay datum",
                (x - 0.073, y - 0.009, x + 0.073, y + 0.009),
                z,
                m["rim"],
            )


def backdrop(m: Mats, role: int, clutter: bool) -> None:
    base = "wood" if role == 1 else "yard"
    slab("Conservation bench and apron", (-5, -8, 17, 18), -0.52, -0.34, m[base], 0.012)
    for i in range(-7, 18):
        y = i * 0.78
        quad(
            "Workshop plank seam or masonry course",
            (-5, y - 0.009, 17, y + 0.009),
            -0.336,
            m["dark"],
        )
    if clutter:
        for x, y in [(-0.88, 2.51), (11.77, 6.48), (11.83, 8.03)]:
            slab(
                "Loose restoration clamp kept outside the frame",
                (x - 0.18, y - 0.37, x + 0.18, y + 0.37),
                -0.332,
                -0.115,
                m["wood"],
                0.055,
            )
        if role == 3:
            slab(
                "Extra seated frieze bracket",
                (1.43, -2.91, 2.84, -2.47),
                -0.33,
                -0.19,
                m["wood"],
                0.041,
            )
            slab(
                "Spare cast support far from aperture plane",
                (8.30, -2.73, 9.44, -2.41),
                -0.33,
                -0.166,
                m["dark"],
                0.05,
            )
    for p, q, size, power in [
        ((-0.6, -1.1, 3.85), (0.52, -0.57, 0), 4.0, 570),
        ((2.5, 1.0, 3.2), (0.71, -0.75, 0), 4.3, 415),
    ]:
        lamp = area(p, size, power)
        lamp.rotation_euler = (
            (Vector(q) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def bench(part: str, patches: dict[str, set[tuple[int, int]]], m: Mats) -> Record:
    # The exposed pale temporary backer is a separate solid below the metal.
    slab(
        "Pale padded backing board visible through apertures",
        (-0.43, -1.74, 11.43, 17.46 if part == "rear" else 11.46),
        -0.32,
        -0.047,
        m["board"],
        0.031,
    )
    for x in (-0.54, 11.46):
        slab(
            "Setting-jig side stop",
            (x - 0.10, -1.24, x + 0.10, 17.43 if part == "rear" else 11.43),
            -0.29,
            0.063,
            m["jig"],
            0.021,
        )
    slab(
        "Dark pad behind upper through-holes",
        (-0.31, -1.37, 11.30, -0.18),
        -0.187,
        -0.095,
        m["dark"],
        0.011,
    )
    solid = sheet(part, patches, 0, False, m)
    z = THICK + 0.007
    for k, (x, y) in BAYS.items():
        lines(x, y, z, m)
        if part == "front":
            badge(k, x + 2.43, y + 5.30, z, m)
    if part == "rear":
        for i in range(3):
            text(
                "Rear row identity",
                str(i + 1),
                5.51,
                2.55 + 6 * i,
                z,
                0.36,
                m["letter"],
            )
        for x in (0, 6):
            lines(x, 12, z, m)
    return solid


def header(
    front: dict[str, set[tuple[int, int]]],
    rear_picture: dict[str, set[tuple[int, int]]],
    flip: bool,
    slide: bool,
    m: Mats,
) -> Record:
    # Both normal aperture surfaces touch with no intervening gap.
    g0 = sheet("rear", rear_picture, 0, flip, m, slide=slide, installed=True)
    g1 = sheet("front", front, THICK, False, m)
    slab(
        "Black pad behind the inspected header keys",
        (-1.22, -1.733, 12.22, -0.19),
        -0.198,
        -0.035,
        m["dark"],
        0.019,
    )
    slab(
        "Fixed headbox hides unused rear plate stock",
        (-1.37, -4.68, 12.37, -1.278),
        0.070,
        0.120,
        m["jig"],
        0.022,
    )
    slab(
        "Fixed inner lip reveals only the matching side tabs",
        (-0.33, -1.278, 11.33, -0.638),
        0.082,
        0.124,
        m["jig"],
        0.020,
    )
    for x in (-0.54, 11.34):
        slab(
            "Cast common guiding end stop",
            (x, -1.64, x + 0.20, 0.69),
            -0.33,
            0.142,
            m["rim"],
            0.022,
        )
    slab(
        "Top bar to which numeral-free socket is fitted",
        (-0.54, -1.964, 11.54, -1.673),
        -0.27,
        0.128,
        m["jig"],
        0.026,
    )
    slab(
        "Front top seating lug",
        (5.24, -1.59, 5.76, -1.35),
        0.083,
        0.151,
        m["rim"],
        0.016,
    )
    for x, X in ((4.975, 5.169), (5.831, 6.023)):
        slab(
            "Cast upper tongue socket shoulder",
            (x, -1.718, X, -1.285),
            -0.11,
            0.131,
            m["jig"],
            0.014,
        )
    for n, x in enumerate((-0.435, 11.441)):
        for y in (-1.46, -0.630, 0.18):
            disc("Common side-stop rivet", x, y, 0.144, 0.044, m["brass"])
    slab(
        "Opaque lower inspection apron masks the actual cut field",
        (-0.61, -0.104, 11.62, 11.59),
        0.083,
        0.16,
        m["jig"],
        0.031,
    )
    return {
        "front": g1,
        "rear": g0,
        "seating_reflected": flip,
        "stop_x": [-0.36, 11.36],
        "upper_socket": [5.169, 5.831],
        "contact_faces": bool(g0["z_surfaces"][1] == g1["z_surfaces"][0]),
    }


def slide_fixture(lower: bool, m: Mats) -> Record:
    slab("Vertical slide channel", (1.5, 0.15, 6.2, 7.8), -0.1, 0.13, m["jig"], 0.075)
    slab("Rear sheet guide", (2.3, 0.15, 3.7, 7.8), 0.14, 0.25, m["rear"], 0.05)
    holes = []
    for i, y in enumerate((1.0, 7.0)):
        disc("Candidate dowel hole", 3.0, y, 0.281, 0.258, m["dark"])
        annulus("Machined detent rim", 3.0, y, 0.282, 0.25, 0.36, m["rim"])
        if i == int(lower):
            disc("Seated brass locking pin", 3.0, y, 0.348, 0.245, m["brass"])
        text(
            "Row register engraving",
            f"ROWS {i + 1}–{i + 2}",
            4.85,
            y,
            0.175,
            0.32,
            m["letter"],
        )
        holes.append([3.0, y, 0.348 if i == int(lower) else 0.281])
    text(
        "Locking mechanism caption",
        "REAR SLIDE LOCK",
        4.0,
        4.05,
        0.267,
        0.38,
        m["letter"],
    )
    return {"detents": holes, "lower": lower}


def target(
    rings: dict[str, tuple[tuple[int, int], tuple[int, int]]], role: int, m: Mats
) -> Record:
    row = 0 if role == 4 else 6
    names = "AB" if role == 4 else "CD"
    for x, X in ((-0.56, -0.12), (5.04, 5.96), (11.12, 11.56)):
        slab(
            "Fixed solid transom mullion",
            (x, -0.58, X, 11.57),
            -0.312,
            0.122,
            m["jig"],
            0.023,
        )
    for y, Y in ((-0.56, -0.11), (5.08, 5.92), (11.10, 11.56)):
        slab(
            "Wide opaque transom crossbar",
            (-0.58, y, 11.58, Y),
            -0.305,
            0.127,
            m["jig"],
            0.022,
        )
    available = {}
    for i, k in enumerate(names):
        ox = 6 * i
        slab(
            "Light backing behind removable clear-sight survey film",
            (ox - 0.08, row - 0.082, ox + 5.08, row + 5.082),
            -0.31,
            -0.052,
            m["film"],
            0.016,
        )
        for u in range(6):
            for v in (row - 0.092, row + 5.030):
                quad(
                    "Horizontal ends of ruled survey chart",
                    (ox + u - 0.010, v - 0.074, ox + u + 0.010, v + 0.076),
                    0.133,
                    m["rim"],
                )
            x = ox + u
            quad(
                "Faint grid on removable film",
                (x - 0.005, row, x + 0.005, row + 5),
                0.035,
                m["line"],
            )
            quad(
                "Faint transverse grid on removable film",
                (ox, row + u - 0.005, ox + 5, row + u + 0.005),
                0.036,
                m["line"],
            )
        s = []
        for x, y in rings[k]:
            u, v = ox + x + 0.5, row + y + 0.5
            annulus(
                "Painted copper reference ring", u, v, 0.177, 0.072, 0.158, m["ring"]
            )
            s.append([u, v, 0.054])
        for a, y in [
            (ox - 0.08, row),
            (ox + 5.08, row),
            (ox - 0.08, row + 5),
            (ox + 5.08, row + 5),
        ]:
            disc("Fitted pane frame corner witness", a, y, 0.139, 0.040, m["rim"])
        badge(k, ox + 2.43, row + 5.30, 0.131, m)
        available[k] = {
            "ring_centers": s,
            "bay": k,
            "chart_corners": [[ox, row, 0.035], [ox + 5, row + 5, 0.035]],
        }
    return {
        "bays": available,
        "front_stop_x": [-0.36, 11.36],
        "exterior_domain": "inside the transom opening",
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != DATA:
        raise ValueError("The geometry receipt refers to a different transom.")
    data = {}

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        f = CAMERAS[role]
        s = g.scene()
        q = 0.66 if request.stage == "prototype" else 1
        g.configure_render(
            s, round(q * f.width), round(q * f.height), preset.threads, preset.samples
        )
        s.view_settings.look = "AgX - Medium High Contrast"
        s.view_settings.exposure = -0.25
        s.cycles.max_bounces = 3
        s.world.use_nodes = True
        b = s.world.node_tree.nodes.get("Background")
        b.inputs["Color"].default_value = (0.40, 0.43, 0.38, 1)
        b.inputs["Strength"].default_value = 0.52
        material_map = palette()
        backdrop(material_map, role, request.extra_clutter or preset.background_clutter)
        front, rear, flip, rings = seated(state)
        rear_survey = survey_rear(rear)
        if role == 1:
            geometry = bench("front", front, material_map)
        elif role == 2:
            geometry = bench("rear", rear_survey, material_map)
        elif role == 3:
            physical = rear if flip else rear_survey
            geometry = header(front, physical, flip, translated(state), material_map)
        elif role == 6:
            geometry = slide_fixture(translated(state), material_map)
        else:
            geometry = target(rings, role, material_map)
        c = g.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.rotation_euler = (0, 0, 0)
        c.data.type = "ORTHO"
        c.data.sensor_fit = "HORIZONTAL"
        c.data.ortho_scale = f.width / f.pitch * UNIT
        data[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": geometry,
        }
        return s

    def inspect(s: Scene, c: Object, capture: Capture) -> Record:
        row = data[(capture.variant, capture.view.id)]
        bpy.context.view_layer.update()
        w, h = s.render.resolution_x, s.render.resolution_y

        def pix(p: P) -> list[float]:
            v = world_to_camera_view(s, c, Vector(xyz(p)))
            return [round(v.x * w, 5), round((1 - v.y) * h, 5)]

        role = row["role"]
        source = row["parts"]
        if role < 3:
            marks = {
                "keys": list(map(pix, source["through_keys"])),
                "tongue": pix(source["tongue"]),
            }
        elif role == 3:
            marks = {
                k: {
                    "keys": list(map(pix, source[k]["through_keys"])),
                    "tongue": pix(source[k]["tongue"]),
                }
                for k in ("front", "rear")
            }
        elif role == 6:
            marks = {"detents": list(map(pix, source["detents"]))}
        else:
            marks = {
                k: {
                    p: list(map(pix, row[p])) for p in ("ring_centers", "chart_corners")
                }
                for k, row in source["bays"].items()
            }
        return row | {
            "pixels": marks,
            "native_size": [w, h],
            "camera_type": c.data.type,
            "device": s.cycles.device,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "captures": [
                {
                    "variant": v.capture.variant,
                    "view": v.capture.view.id,
                    "path": v.capture.relative_path.as_posix(),
                    "sha256": v.sha256,
                    "findings": v.findings,
                }
                for v in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
