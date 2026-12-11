"""Native CPU photographs of folded stock, physical mounts, and pinned cutting tools."""

from itertools import pairwise
from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy
import numpy as np
from bpy.types import Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as bg
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .fixtures import (
    Chart,
    Mats,
    P2,
    P3,
    carve,
    circle,
    lettering,
    line,
    mesh,
    palette,
    prism,
    ring,
    stock_tag,
)
from .geometry import (
    DETENTS,
    KEYS,
    ORDER,
    RADIUS_MM,
    REAR_ORDER,
    WORLDS,
    World,
    fabrication,
    mounted,
)
from .layout import HEIGHT, NATIVE_WIDTH, UNITS, WIDTH, geometry, which

SURVEY_POS = ((347, 113), (1033, 113), (347, 570), (1033, 570))
THICKNESS_M = 0.0027
SHIELD_PAD = 13
GAUGE_RADIUS = 161


def hull(points: list[P2]) -> list[P2]:
    def chain(course: list[P2]) -> list[P2]:
        track = []
        for p in course:
            while len(track) > 1:
                o, a = track[-2:]
                if (a[0] - o[0]) * (p[1] - o[1]) > (a[1] - o[1]) * (p[0] - o[0]):
                    break
                track.pop()
            track.append(p)
        return track

    nodes = sorted(set(points))
    return chain(nodes)[:-1] + chain(nodes[::-1])[:-1]


def stock_volume(obj: Object) -> float:
    """Check the geometry actually delivered to the engine."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    good = all(edge.is_manifold for edge in bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    result = abs(bm.calc_volume(signed=True))
    bm.to_mesh(obj.data)
    bm.free()
    if not good or result <= 0:
        raise ValueError(f"Invalid physical solid: {obj.name}: {result}")
    return result


def hidden_transport(obj: Object) -> None:
    """The stock enclosed by the matte transit pad has no exterior light paths."""
    obj.visible_diffuse = False
    obj.visible_shadow = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def physical_faces(
    name: str,
    origin: Vector,
    rays_mm: np.ndarray,
    material: bpy.types.Material,
    paint_hidden_faces: bool,
) -> Record:
    ends = [origin + Vector((x, -y, z)) * 0.001 for x, y, z in rays_mm]
    masses = []
    for i, (v, w) in enumerate(pairwise(ends)):
        top = (origin, v, w)
        stock = mesh(
            f"{name} physical face {i + 1}",
            [*top, *(p + Vector((0, 0, -THICKNESS_M)) for p in top)],
            [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
            material,
        )
        masses.append(stock_volume(stock))
        # Entire internal faces are physically occluded by the transport shield.
        # They still cast camera rays so the capture is also a visibility test.
        if paint_hidden_faces and i in (1, 2):
            hidden_transport(stock)
    return {
        "hub_m": list(origin),
        "ends_m": list(map(list, ends)),
        "volumes_m3": masses,
    }


def key_profile(code: str, x: float, y: float, scale: float) -> list[list[P2]]:
    if code == "round":
        return [circle(x, y, 13 * scale)]
    if code == "fork":
        return [circle(x + scale * offset, y, 8.2 * scale) for offset in (-17, 17)]
    if code == "square":
        r = 14 * scale
        return [[(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]]
    if code == "slot":
        h, r = 18 * scale, 8.5 * scale
        return [hull([*circle(x - h, y, r), *circle(x + h, y, r)])]
    raise ValueError(code)


def key_tag(
    chart: Chart, x: float, y: float, z: float, code: str, scale: float, m: Mats
) -> Record:
    chart.block(
        "Black liner under drilled rear tab",
        x,
        y,
        z - 5,
        (90 * scale, 44 * scale, 3),
        m["cavity"],
        2,
    )
    tab = chart.block(
        "Actual bronze rear locator",
        x,
        y,
        z,
        (96 * scale, 51 * scale, 5),
        m["gold"],
        2.6,
    )
    for shape in key_profile(code, x, y, scale):
        carve(
            tab, prism(chart, "Through hole cutter", shape, z - 8, z + 10, m["cavity"])
        )
    return {
        "key": code,
        "coordinate": [x, y, z + 2.6],
        "scale": scale,
        "volume_m3": stock_volume(tab),
    }


def weighted_centroid(nodes: list[P2]) -> P2:
    v = np.array(nodes)
    lengths = np.linalg.norm(np.roll(v, 1, axis=0) - np.roll(v, 2, axis=0), axis=1)
    a, b = np.average(v, axis=0, weights=lengths)
    return float(a), float(b)


def shielding_pad(
    chart: Chart,
    x: float,
    y: float,
    symbol: tuple[int, ...],
    world_wide: int,
    metal: str,
    m: Mats,
) -> Record:
    origin = chart.point(x, y, 0)
    a, b = fabrication(symbol)
    fixed = [0, 1, 3, 4]
    if not np.array_equal(a[fixed], b[fixed]):
        raise ValueError("A retained outer face would change under recalibration.")

    def all_points(rays: np.ndarray) -> list[P3]:
        return [
            chart.projected(origin + Vector((u, -v, w)) * 0.001)
            for u, v, w in rays * RADIUS_MM
        ]

    p, q = all_points(a), all_points(b)
    target = [(x, y), p[1][:2], p[2][:2], p[3][:2], q[2][:2]]
    shield = hull(
        [
            (u + du, v + dv)
            for u, v in target
            for du in (-SHIELD_PAD, SHIELD_PAD)
            for dv in (-SHIELD_PAD, SHIELD_PAD)
        ]
    )
    guard = min(
        float(
            ((bx - ax) * (v - ay) - (by - ay) * (u - ax)) / np.hypot(bx - ax, by - ay)
        )
        for u, v in target
        for (ax, ay), (bx, by) in pairwise(shield + shield[:1])
    )
    assert guard >= SHIELD_PAD - 1e-5
    top = max(point[2] for point in [*p[1:4], *q[1:4]]) + 16
    # Stable foam legs lie on the two outside folds and the plywood cradle.
    piece = physical_faces(
        "Cut canopy", origin, (a if world_wide == 5 else b) * RADIUS_MM, m[metal], True
    )
    prism(chart, "Opaque padded travel shield", shield, top - 8, top, m["shield"])
    stitch_origin = np.mean(np.array(shield), axis=0)
    seam = [
        tuple(stitch_origin + (np.array(v) - stitch_origin) * 0.925) for v in shield
    ]
    line(chart, "Shield perimeter seam", seam, top + 0.6, 1.1, m["stitch"], True)
    marks = []
    for index, token in enumerate(symbol):
        if index in (0, 3):
            u, v = weighted_centroid(
                [(x, y), *[row[:2] for row in p[index : index + 2]]]
            )
            # Solve the fixed outer face's actual camera-normal height here.
            vertices = np.array([(x, y, 0), *p[index : index + 2]])
            w = np.linalg.solve(
                np.c_[vertices[:, :2], np.ones(3)].T, np.array([u, v, 1])
            )
            h = float(w @ vertices[:, 2])
            # Fastened flat marker collar with one base seated on its face.
            lo = h - 11
            prism(
                chart, "Outer-face stamp boss", circle(u, v, 24), lo, h + 13, m[metal]
            )
            elev = h + 13
        else:
            j = 1 if index == 1 else 3
            axy = np.array(p[j][:2])
            txy = np.average(
                [(x, y), axy, stitch_origin], axis=0, weights=[0.16, 0.72, 0.12]
            )
            u, v = map(float, txy)
            sx, sy, sd = np.array(p[j]) * 0.59 + np.array([x, y, 0]) * 0.41
            # A fixed jaw grips one spoke, rises through the slip-in pad lip,
            # and exposes the face-specific key independently of the other jaw.
            dist = top + 5 - sd
            chart.block(
                "Fixed inward-face clip foot", sx, sy, sd - 3, (26, 24, 9), m[metal], 2
            )
            chart.block(
                "Inward-face clip neck",
                sx,
                sy,
                sd + dist / 2,
                (22, 18, dist),
                m[metal],
                2,
            )
            travel = np.array([u - sx, v - sy])
            body_stop = np.array([u, v]) - travel * min(
                18.0 / np.linalg.norm(travel), 0.55
            )
            line(
                chart,
                "Raised bent stock clip arm",
                [(sx, sy), tuple(body_stop)],
                top + 5,
                10,
                m[metal],
            )
            chart.block(
                "Independent inner-face tag holder",
                u,
                v,
                top + 9,
                (63, 55, 12),
                m[metal],
                5,
            )
            elev = top + 15.2
        stock_tag(chart, u, v, elev, token, m)
        marks.append(
            {"coordinate": [u, v, elev + 3.35], "tool": token, "inner": index in (1, 2)}
        )
    start = np.asarray((x, y, 0.0))
    lead = start + 0.84 * (p[0] - start)
    seam = start + 0.48 * (p[2] - start)
    chart.block(
        "Gold clamp on the common start seam",
        lead[0],
        lead[1],
        lead[2] + 2,
        (32, 25, 10),
        m["start_seam"],
        3,
    )
    middle_color = "rear_seam" if metal == "teal" else "front_seam"
    chart.block(
        "Stem seated at the middle joint",
        seam[0],
        seam[1],
        (top + seam[2]) / 2,
        (11, 11, top - seam[2] + 3),
        m[middle_color],
        2,
    )
    prism(
        chart,
        "Exposed middle joint tab",
        circle(seam[0], seam[1], 13),
        top,
        top + 5,
        m[middle_color],
    )

    return piece | {
        "stamps": marks,
        "shield_polygon": [list(v) for v in shield],
        "min_shield_pad_screen_px": guard,
        "depth_guard_screen_px": 8,
        "invariant_outer_rays": np.array_equal(a[fixed], b[fixed]),
        "start_mark": [lead[0], lead[1], lead[2] + 7],
        "middle_mark": [seam[0], seam[1], top + 5],
        "seam_joints_m": [list(chart.point(*position)) for position in (lead, seam)],
    }


def shed_floor(chart: Chart, role: int, m: Mats, dressed: bool) -> None:
    h = HEIGHT[role]
    level = -583 if role in (3, 4) else -201
    chart.block(
        "Stonemason aisle grout bedding",
        680,
        h / 2,
        level - 19,
        (1600, h + 125, 34),
        m["floor"],
        0,
    )
    for row, y in enumerate(range(-30, h + 136, 198)):
        for x in range(-120 - 140 * (row % 2), WIDTH + 260, 314):
            chart.block(
                "Old limestone aisle flags",
                x,
                y,
                level,
                (308, 191, 12),
                m["stone" if role in (1, 5) else "darkstone"],
                3,
            )
    if not dressed:
        return
    for x in (22, 1358):
        chart.block(
            "Weathered oak tread along rack",
            x,
            h / 2,
            -132,
            (43, h - 43, 25),
            m["wood"],
            4,
        )
    # Peripheral restoration implements stay outside the survey and mask footprints.
    if role in (1, 2, 5):
        for x in (81, 1290):
            chart.block(
                "Leather handling pad", x, h - 35, -112, (79, 44, 15), m["linen"], 6
            )
    else:
        for x in (119, 1260):
            prism(
                chart,
                "Loose iron spacer",
                circle(x, h - 52, 22, 6),
                -158,
                -146,
                m["trim"],
            )


def stock_survey(chart: Chart, world: World, rear: bool, m: Mats) -> Record:
    parts = []
    for y in (72, 529, 931):
        chart.block(
            "Timber survey rack cross rail", 690, y, -67, (1270, 31, 39), m["wood"], 5
        )
        for x in (82, 280, 609, 768, 1090, 1292):
            prism(chart, "Rack rail screw", circle(x, y, 6, 14), -48, -46, m["trim"])
    for i, (x, y) in enumerate(SURVEY_POS):
        label = REAR_ORDER[i] if rear else ORDER[i]
        profile = world.rear[KEYS.index(label)] if rear else world.front[i]
        metal = "teal" if rear else "copper"
        chart.block("Central shipping socket", x, y, -23, (65, 40, 49), m["trim"], 4)
        part = shielding_pad(chart, x, y, profile, world.wide_pitch, metal, m)
        lx, ly, lz = x, y - 61, 4
        chart.block(
            "Plaque extension of common underside carrier",
            x,
            y - 37,
            -16,
            (66, 75, 16),
            m[metal],
            3,
        )
        if rear:
            part["key"] = key_tag(chart, lx, ly, lz, label, 1, m)
        else:
            lettering(chart, lx, ly, lz, label, m)
            part["label"] = {"coordinate": [lx, ly, lz + 7.5], "name": label}
        parts.append(part)
    return {"parts": parts}


def installed(chart: Chart, world: World, offset: int, m: Mats) -> Record:
    parts = []
    chart.block(
        "Opaque full worktable over dry-fit fan interiors",
        690,
        328,
        -113,
        (1424, 700, 29),
        m["wood"],
        6,
    )
    for x in (49, 1329):
        chart.block(
            "Paired table legs grounded in the arcade",
            x,
            328,
            -364,
            (50, 575, 450),
            m["wood"],
            2,
        )
    for y in (91, 557):
        chart.block(
            "Fixed dry-fit cradles timber runners",
            688,
            y,
            -72,
            (1276, 47, 43),
            m["wood"],
            5,
        )
    for n, x in enumerate((349, 1031), offset):
        label = ORDER[n]
        a, b = mounted(world, label)
        if not np.allclose(a[[0, 4]], b[[0, 4]], atol=1e-9, rtol=0):
            raise ValueError("The mounted halves do not share both terminating spokes.")
        hub = chart.point(x, 327, -505).copy()
        front = physical_faces("Assembled front half", hub, a, m["copper"], True)
        rear = physical_faces("Assembled rear half", hub, b, m["teal"], True)
        # The underside tray below the face datum is above the sheet from this
        # camera. It hides all fan surfaces but leaves actual carrier jaws in view.
        chart.block(
            "Opaque support tray with uniform rear socket",
            x,
            328,
            -36,
            (593, 435, 13),
            m["plate"],
            12,
        )
        chart.block("Carrier bed insert", x, 327, -28, (538, 375, 3), m["black"], 9)
        for sign, color in ((-1, "copper"), (1, "teal")):
            front_y, far_y = 327 - 14 * sign, 327 + 142 * sign
            outline = [
                (x - 238, front_y),
                (x - 178, far_y),
                (x + 178, far_y),
                (x + 238, front_y),
            ]
            if sign == 1:
                outline.reverse()
            prism(chart, "Front and rear carriage cheek", outline, -24, -8, m[color])
            for j in (-1, 1):
                prism(
                    chart,
                    "Recessed cheek mounting screw",
                    circle(x + j * 152, 327 + 98 * sign, 7.5, 12),
                    -8,
                    -5,
                    m["steel"],
                )
        chart.block(
            "The shared machined hub shaft seat",
            x,
            327,
            -2,
            (485, 37, 25),
            m["trim"],
            7,
        )
        for x1 in (x - 218, x + 218):
            prism(
                chart,
                "In-line shared hinge barrel rim",
                circle(x1, 327, 22),
                10.5,
                14.5,
                m["start_seam" if x1 > x else "steel"],
            )
        prism(
            chart,
            "Underside hub shaft and bearing",
            circle(x, 327, 12),
            -505,
            16,
            m["trim"],
        )
        prism(
            chart,
            "Circular seat round the common sleeve",
            circle(x, 327, 48),
            13,
            18,
            m["black"],
        )
        ring(chart, "Machined sleeve bevel", x, 327, 43, 48, 18.05, m["steel"])
        prism(
            chart,
            "Shared center hex bolt head",
            circle(x, 327, 24, 6),
            18,
            27,
            m["steel"],
        )
        lettering(chart, x, 241, -4, label, m)
        rear_key = key_tag(chart, x, 415, -4, world.paired[n], 1.38, m)
        parts.append(
            {
                "label": {"coordinate": [x, 241, 3.5], "name": label},
                "key": rear_key,
                "bolt_center": [x, 327, 27],
                "front_world": front,
                "rear_world": rear,
                "same_hub_and_radial_sockets": True,
            }
        )
    return {"parts": parts}


def indexed_bores(
    chart: Chart, x: float, y: float, base: Object, m: Mats
) -> tuple[list[P2], float]:
    bore_positions = [
        (
            x + GAUGE_RADIUS * cos(-tau * n / 32),
            y + GAUGE_RADIUS * sin(-tau * n / 32),
        )
        for n in range(DETENTS)
    ]
    # Shape the full bolt circle as actual cylindrical bores and then fit
    # brass annular bushings in the visible part of every index hole.
    points = []
    faces = []
    for bx, by in bore_positions:
        outline = circle(bx, by, 5.9, 16)
        i, size = len(points), len(outline)
        points.extend(chart.point(u, v, h) for h in (-44, 3) for u, v in outline)
        faces.extend(
            [
                tuple(range(i, i + size)),
                tuple(range(i + 2 * size - 1, i + size - 1, -1)),
            ]
        )
        faces.extend(
            (i + k, i + k + size, i + (k + 1) % size + size, i + (k + 1) % size)
            for k in range(size)
        )
    cutter = mesh("Thirty-two exact indexed bores", points, faces, m["cavity"])
    carve(base, cutter)
    volume = stock_volume(base)
    for bx, by in bore_positions:
        ring(chart, "Brass bushing rim", bx, by, 4.4, 7.2, -9.2, m["ivory"])
        prism(chart, "Dark bore well", circle(bx, by, 4.45, 14), -43, -41, m["black"])
    return bore_positions, volume


def seam_template(chart: Chart, indices: tuple[int, int], m: Mats) -> Record:
    x, y = 690, 861
    chart.block("Oak jig backing", x, y, -61, (400, 419, 28), m["wood"], 8)
    base = chart.block(
        "Full-turn template jig", x, y, -29, (374, 390, 39), m["plate"], 9
    )
    holes, volume = indexed_bores(chart, x, y, base, m)
    prism(chart, "Flat template leaf", circle(x, y, 142, 96), -9, -5, m["ivory"])
    pins = [0, *[(-index) % DETENTS for index in indices]]
    for pin, color in zip(pins, ("start_seam", "front_seam", "rear_seam"), strict=True):
        u, v = holes[pin]
        end = (x + (u - x) * 0.93, y + (v - y) * 0.93)
        line(chart, "Preprinted template ray", [(x, y), end], -4.5, 4.5, m[color])
        prism(chart, "Indexed template pin", circle(u, v, 4.4, 16), -35, 5, m[color])
        prism(
            chart,
            "Polished template pin shoulder",
            circle(u, v, 8.7),
            7,
            10.5,
            m["steel"],
        )
        prism(chart, "Colored pin cap", circle(u, v, 3.5), 10.5, 11.6, m[color])
    prism(chart, "Template pivot", circle(x, y, 8, 24), -5, -2, m["black"])
    return {
        "pivot": [x, y, -2],
        "hole_centers": [[u, v, -9.2] for u, v in holes],
        "clockwise_pin_indices": [0, *indices],
        "stock_volume_m3": volume,
    }


def angle_tools(chart: Chart, wide: int, m: Mats) -> Record:
    tools = []
    for j, (symbol, step) in enumerate(zip((3, 4, 5), (3, 4, wide), strict=True)):
        x, y = 256 + 434 * j, 376
        chart.block(
            "Clamped oak backing under indexing plate",
            x,
            y,
            -61,
            (393, 520, 29),
            m["wood"],
            9,
        )
        base = chart.block(
            "Machined blind indexing plate", x, y, -29, (377, 487, 39), m["plate"], 9
        )
        bore_positions, volume = indexed_bores(chart, x, y, base, m)
        end = -tau * step / 32
        r = GAUGE_RADIUS - 7
        wedge = [(x, y), (x + r, y), (x + r * cos(end), y + r * sin(end))]
        prism(chart, "Actual angle-setting cutter", wedge[::-1], -8, 2, m["tool"])
        for k in (0, step):
            tx, ty = bore_positions[k]
            line(
                chart,
                "Cutter edge aligned to pin center",
                [(x, y), (tx, ty)],
                3.5,
                1.25,
                m["gold"],
            )
            prism(
                chart,
                "Seated angular-index pin",
                circle(tx, ty, 4.2),
                -33,
                8,
                m["steel"],
            )
            prism(
                chart,
                "Polished index pin shoulder",
                circle(tx, ty, 8.7),
                7,
                10.5,
                m["steel"],
            )
        prism(
            chart, "Cutting tool central pivot", circle(x, y, 9, 20), -9, 5.2, m["trim"]
        )
        sx, sy = x + 109 * cos(end / 2), y + 109 * sin(end / 2)
        stock_tag(chart, sx, sy, 2.03, symbol, m)
        tools.append(
            {
                "family": symbol,
                "tag": [sx, sy, 5.4],
                "pivot": [x, y, 5.2],
                "ring_radius": GAUGE_RADIUS,
                "hole_centers": [[u, v, -9.2] for u, v in bore_positions],
                "indexed_pins": [0, step],
                "stock_volume_m3": volume,
            }
        )
    return {"tools": tools}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError(
            "Physical canopy plan differs from the exact production worlds."
        )
    data = {}

    def prepare(capture: Capture) -> Scene:
        role, state = which(capture.variant, capture.view.id)
        chart = Chart(role)
        s = bg.scene()
        width = 936 if request.stage == "prototype" else NATIVE_WIDTH
        bg.configure_render(
            s,
            width,
            round(width * HEIGHT[role] / WIDTH),
            preset.threads,
            preset.samples,
        )
        s.view_settings.look = "AgX - Medium High Contrast"
        s.view_settings.exposure = -0.29
        s.cycles.max_bounces = 2
        s.cycles.seed = 54
        s.world.use_nodes = True
        env = s.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.46, 0.44, 0.39, 1)
        env.inputs["Strength"].default_value = 0.58
        m = palette()
        shed_floor(chart, role, m, request.extra_clutter or preset.background_clutter)
        light = area(chart.point(345, 192, 920), 0.83, 39)
        chart.orient(light)
        fill = area(chart.point(1081, 710, 1450), 1.15, 29)
        chart.orient(fill)
        world = WORLDS[state]
        if role in (1, 2):
            parts = stock_survey(chart, world, role == 2, m)
        elif role in (3, 4):
            parts = installed(chart, world, 2 * (role - 3), m)
        else:
            parts = angle_tools(chart, world.wide_pitch, m) | {
                "template": seam_template(chart, world.template, m)
            }
        c = bg.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.data.type, c.data.sensor_fit = "ORTHO", "HORIZONTAL"
        c.data.ortho_scale = WIDTH * UNITS
        chart.orient(c)
        data[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": parts,
        }
        return s

    def inspect(s: Scene, camera: Object, capture: Capture) -> Record:
        row = data[(capture.variant, capture.view.id)]
        chart = Chart(row["role"])
        w, h = s.render.resolution_x, s.render.resolution_y

        def pixel(p: list[float]) -> list[float]:
            r = world_to_camera_view(s, camera, chart.point(*p))
            return [round(r.x * w, 6), round((1 - r.y) * h, 6)]

        locators = []
        for obj in row["parts"].get("parts", []):
            f = {}
            if "label" in obj:
                f["label"] = pixel(obj["label"]["coordinate"])
            if "key" in obj:
                f["key"] = {
                    "center": pixel(obj["key"]["coordinate"]),
                    "scale": obj["key"]["scale"],
                }
            if "stamps" in obj:
                f["stamps"] = [pixel(p["coordinate"]) for p in obj["stamps"]]
            if "bolt_center" in obj:
                f["bolt"] = pixel(obj["bolt_center"])
            if "start_mark" in obj:
                f["seams"] = {
                    name: pixel(obj[name + "_mark"]) for name in ("start", "middle")
                }
            locators.append(f)
        tools = [
            {
                "tag": pixel(r["tag"]),
                "pivot": pixel(r["pivot"]),
                "holes": [pixel(p) for p in r["hole_centers"]],
            }
            for r in row["parts"].get("tools", [])
        ]
        reader = {"locators": locators, "tools": tools}
        if "template" in row["parts"]:
            template = row["parts"]["template"]
            reader["template"] = {
                "pivot": pixel(template["pivot"]),
                "holes": [pixel(p) for p in template["hole_centers"]],
            }
        return row | {
            "reader": reader,
            "device": s.cycles.device,
            "projection": camera.data.type,
            "size": [w, h],
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": k.capture.variant,
                    "view": k.capture.view.id,
                    "path": k.capture.relative_path.as_posix(),
                    "sha256": k.sha256,
                    "findings": k.findings,
                }
                for k in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
