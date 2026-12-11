"""Exact tapered body, actual hidden start contact and floor survey details."""

from math import asin, atan2, cos, sin, tau

import bmesh
import bpy
from bpy.types import Object
from mathutils import Vector

from spatial_benchmark.dataset.authoring.spec import Record

from .fixtures import (
    Mats,
    block,
    disk,
    geom,
    mute_secondary,
    poly,
    ring,
    ring_points,
    ruler,
    text,
    tiled,
)
from .geometry import World
from .layout import P3

SIDES = 256
WIN = (-0.83, -0.675, 0.70, 0.675)
SLIT = (0.0005, -0.008, 0.402, 0.008)
REG = {"triangle": (-0.24, 0.39), "square": (-0.14, -0.43)}


def solid_frustum(
    w: World, small_center: P3, e: P3, u: P3, v: P3, m: Mats, inspection: bool = False
) -> tuple[Object, Record]:
    s = Vector(small_center)
    axis, side, trans = map(Vector, (e, u, v))
    rings = []
    for length, r in ((0, w.small), (w.span, w.large)):
        rings.extend(
            s
            + length * axis
            + r * (cos(j * tau / SIDES) * side + sin(j * tau / SIDES) * trans)
            for j in range(SIDES)
        )
    faces = [tuple(range(SIDES - 1, -1, -1)), tuple(range(SIDES, 2 * SIDES))]
    faces.extend(
        (j, (j + 1) % SIDES, (j + 1) % SIDES + SIDES, j + SIDES) for j in range(SIDES)
    )
    o = geom("One continuous solid right tapered roller", rings, faces, m["metal"])
    o.data.materials.append(m["illuminated_seam" if inspection else "red"])
    # The red line is the actual material on the conical side, not a detached mark.
    for j in (0, SIDES - 1):
        o.data.polygons[2 + j].material_index = 1
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    watertight = all(x.is_manifold for x in bm.edges)
    v3 = abs(bm.calc_volume(signed=True))
    bm.to_mesh(o.data)
    bm.free()
    if not watertight or v3 < 0.7:
        raise ValueError(
            "The physical conical drum is not a positive-volume connected solid."
        )
    return o, {
        "physical_radii_m": [w.small, w.large],
        "axle_span_m": w.span,
        "positive_volume_m3": v3,
        "manifold": watertight,
        "generator_attached": True,
    }


def opening_plate(
    name: str,
    width: float,
    height: float,
    opening: float,
    z: float,
    m: Mats,
    finish: str = "slate",
) -> None:
    src = ring_points(0, 0, opening, SIDES)
    ext = []
    for x, y in src:
        d = min(width / max(0.0001, abs(x)), height / max(0.0001, abs(y)))
        ext.append((x * d, y * d))
    points = [(u, v, q) for q in (z - 0.065, z) for u, v in [*src, *ext]]
    n = SIDES
    faces = []
    for k in range(n):
        j = (k + 1) % n
        faces.extend(
            [
                (k, j, j + n, k + n),
                (k + 2 * n, k + 3 * n, j + 3 * n, j + 2 * n),
                (k, k + 2 * n, j + 2 * n, j),
                (k + n, j + n, j + 3 * n, k + 3 * n),
            ]
        )
    geom(name, points, faces, m[finish])


def end_fixture(w: World, small: bool, m: Mats, dressed: bool) -> Record:
    val = w.small if small else w.large
    inside = w.large if small else w.small
    o, _ = solid_frustum(
        w,
        (0, 0, 0.112 if small else 0.112 - w.span),
        (0, 0, -1 if small else 1),
        (0, -1, 0),
        (1, 0, 0),
        m,
    )
    mute_secondary(o)
    s = 1.58 if small else 1.815
    h = 1.02 if small else 1.49
    opening_plate(
        "Opaque load cradle around a clear central bore",
        s + 0.15,
        1.52 if small else h + 0.13,
        0.865 if small else val + 0.006,
        -0.008,
        m,
        "wood",
    )
    opening_plate(
        "Opaque axial gauge mask with real matched opening",
        s,
        h,
        val - 0.005,
        0.1133 if small else 0.1115,
        m,
    )
    band = "gold" if small else "teal"
    disk(
        "Actual calibrated circular roller head",
        0,
        0,
        val - 0.016,
        0.1117,
        0.115,
        m["bronze" if small else "metal"],
        SIDES,
    )
    ring(
        "Outer marking trommel edge at contact radius",
        0,
        0,
        val - 0.027,
        val,
        0.1153,
        m[band],
        SIDES,
    )
    for x, y in [
        (-s + 0.14, -h + 0.14),
        (s - 0.14, -h + 0.14),
        (-s + 0.14, h - 0.14),
        (s - 0.14, h - 0.14),
    ]:
        disk("Case head screw", x, y, 0.023, 0.111, 0.118, m["metal"], 16)
    for j in range(16):
        if j == 12:
            continue
        x, y = (val - 0.13) * cos(tau * j / 16), (val - 0.13) * sin(tau * j / 16)
        disk("Axial roller rivet", x, y, 0.015, 0.115, 0.127, m["gold"], 16)
    disk("Actual axle center boss", 0, 0, 0.172, 0.115, 0.148, m["black"])
    if small:
        block(
            "Single bronze axle key",
            (-0.023, -0.088, 0.147),
            (0.023, 0.088, 0.154),
            m["gold"],
            0.007,
        )
    else:
        for x in (-0.046, 0.046):
            block(
                "Paired key on the other axial shoulder",
                (x - 0.015, -0.088, 0.147),
                (x + 0.015, 0.088, 0.154),
                m["teal"],
                0.005,
            )
    poly(
        "Seam pigment continues visibly from the curved rim face",
        [
            (-0.017, -val + 0.001),
            (0.017, -val + 0.001),
            (0.016, -val + 0.157),
            (-0.016, -val + 0.157),
        ],
        0.11535,
        0.1158,
        m["red"],
    )
    gauge = ruler(-1.286 if small else -1.52, -h + 0.081, 0.149, 0.5, 5, m)
    if dressed:
        block(
            "Restoration cloth in the opposite top margin",
            (s - 0.24, h - 0.11, 0.09),
            (s - 0.07, h - 0.018, 0.136),
            m["wood"],
            0.024,
        )
    return {
        "face": "small" if small else "large",
        "center": [0, 0, 0.1153],
        "expected_radius_m": val,
        "true_edge_probe": [val, 0, 0.1153],
        "seam": [0, -val + 0.09, 0.1158],
        "scale": gauge,
        "covered_other_radius_m": inside,
        "positive_mask_overlap_m": 0.005,
    }


def axle_fixture(w: World, m: Mats, dressed: bool) -> Record:
    tiled((-0.5, -1.5, 2.5, 1.0), m, z=-0.08)
    block(
        "Axle measurement cradle",
        (-0.36, -0.75, -0.05),
        (1.93, 0.36, 0.083),
        m["wood"],
        0.041,
    )
    block(
        "Indigo setting cloth on axle station",
        (-0.32, -0.70, 0.081),
        (1.93, 0.34, 0.096),
        m["slate"],
        0.03,
    )
    length = w.span
    block(
        "Actual bare axle stock",
        (-0.16, -0.065, 0.10),
        (length + 0.16, 0.065, 0.227),
        m["metal"],
        0.021,
    )
    for x, kind in [(0, "gold"), (length, "teal")]:
        block(
            "Seated indexed axle shoulder",
            (x - 0.028, -0.145, 0.10),
            (x + 0.028, 0.145, 0.267),
            m[kind],
            0.01,
        )
        block(
            "Narrow engraved witness of actual end plane",
            (x - 0.003, -0.151, 0.259),
            (x + 0.003, 0.151, 0.273),
            m["ivory"],
            0.001,
        )
        block(
            "Attached index finger at the same axial plane",
            (x - 0.005, -0.48, 0.114),
            (x + 0.005, -0.14, 0.124),
            m[kind],
            0,
        )
        offsets = (0,) if kind == "gold" else (-0.087, 0.087)
        for q in offsets:
            block(
                "The actual rim key reference",
                (x - 0.013, q - 0.012, 0.273),
                (x + 0.013, q + 0.012, 0.288),
                m["black"],
                0.008,
            )
    block(
        "Standard protective cloth folded behind the bare spindle",
        (0.03, 0.19, 0.099),
        (1.25, 0.264, 0.132),
        m["wood"],
        0.012,
    )
    scale = ruler(0, -0.589, 0.129, 1.6, 16, m)
    for q in (0.4, 0.8, 1.2):
        text(f"{q:.1f}", q, -0.63, 0.136, 0.04, m["ivory"])
    if dressed:
        block(
            "A small wrench away from the measured shoulders",
            (1.63, -0.25, 0.102),
            (1.86, -0.201, 0.15),
            m["metal"],
            0.017,
        )
    return {
        "shoulders": [[0, -0.323, 0.124], [length, -0.323, 0.124]],
        "span_m": length,
        "scale": scale,
        "span_measured_along_axis": True,
    }


def slab_paving(m: Mats, inside: bool) -> None:
    x0, y0, x1, y1 = WIN
    z = -0.096 if inside else 0
    # Stone finishes outside the inspection pocket share the exact rolling plane.
    for i in range(-11, 4):
        for j in range(-6, 6):
            u, v = i * 0.5, j * 0.5
            X, Y = u + 0.496, v + 0.496
            A, B, C, D = max(u, x0), max(v, y0), min(X, x1), min(Y, y1)
            if A >= C or B >= D:
                pieces = [(u, v, X, Y)]
            else:
                pieces = [(u, v, A, Y), (C, v, X, Y), (A, v, C, B), (A, D, C, Y)]
            for a, b, c, d in pieces:
                if c - a > 0.006 and d - b > 0.006:
                    block(
                        "True square terrace flag with the launch pocket cut away",
                        (a, b, z - 0.22),
                        (c, d, z),
                        m["stone"],
                        0.003,
                    )
    if inside:
        # A continuous mortar backing around the inspection pocket blocks
        # grazing views through the joints between individual pavers.
        regions = [
            (-5.8, -3.4, x0, 3.4),
            (x1, -3.4, 2.4, 3.4),
            (x0, -3.4, x1, y0),
            (x0, y1, x1, 3.4),
        ]
        for a, b, c, d in regions:
            block(
                "Completely opaque backing behind the terrace paver joints",
                (a, b, -0.377),
                (c, d, -0.302),
                m["mortar"],
                0,
            )
    else:
        block(
            "Mortar beneath the open terrace outside the glass",
            (-5.8, -3.4, -0.24),
            (1.9, 3.4, -0.005),
            m["mortar"],
            0,
        )


def window(inside: bool, m: Mats) -> Record:
    x, y, X, Y = WIN
    a, b, c, d = SLIT
    clear = bpy.data.materials.new("Clear load-bearing launch glass")
    clear.use_nodes = True
    nodes = clear.node_tree.nodes
    nodes.clear()
    shader = nodes.new("ShaderNodeBsdfTransparent")
    shader.inputs["Color"].default_value = (0.98, 0.995, 0.99, 1)
    dst = nodes.new("ShaderNodeOutputMaterial")
    clear.node_tree.links.new(shader.outputs["BSDF"], dst.inputs["Surface"])
    glazing = block(
        "Actual level pane covering the entire launch inspection pocket",
        (x, y, -0.020),
        (X, Y, 0),
        clear,
        0,
    )
    mute_secondary(glazing)
    # The clear window is modeled by its reference surfaces and the actual
    # matte inner mask. Both sides have the same flush ceramic fiducials.
    for x0, y0, x1, y1 in [(x, y, a, Y), (c, y, X, Y), (a, y, c, b), (a, d, c, Y)]:
        block(
            "Lightproof window backing outside the physical inspection slot",
            (x0, y0, -0.068),
            (x1, y1, -0.021),
            m["slate"],
            0,
        )
    for x0, y0, x1, y1 in [
        (x - 0.05, y - 0.05, x, Y + 0.051),
        (X, y - 0.05, X + 0.05, Y + 0.05),
        (x, y - 0.053, X, y),
        (x, Y, X, Y + 0.05),
    ]:
        block(
            "Flush metal frame supporting the launch glass",
            (x0, y0, -0.101),
            (x1, y1, 0.001),
            m["metal"],
            0.004,
        )
    ring(
        "Actual brass ring centered at the initial loaded contact",
        0,
        0,
        0.018,
        0.044,
        -0.0715 if inside else 0.002,
        m["gold"],
        128,
    )
    best = {}
    for kind, (u, v) in REG.items():
        e = 0.086
        outline = (
            [(u - e, v - e), (u + e, v - e), (u, v + e)]
            if kind == "triangle"
            else [(u - e, v - e), (u + e, v - e), (u + e, v + e), (u - e, v + e)]
        )
        poly(
            "Through-thickness orientation inset " + kind,
            outline,
            -0.074,
            0.003,
            m[kind],
        )
        best[kind] = [u, v, -0.0745 if inside else 0.0035]
    return {"toe": [0, 0, -0.0715 if inside else 0.002], "keys": best}


def arrow(w: World, m: Mats) -> Record:
    x = -0.50
    y = 0.228 * w.sense
    width = 0.119
    e = y + 0.122 * w.sense
    draw = [
        (x, e),
        (x + width, y),
        (x + 0.04, y),
        (x + 0.04, y - 0.246 * w.sense),
        (x - 0.04, y - 0.246 * w.sense),
        (x - 0.04, y),
        (x - width, y),
    ]
    if w.sense < 0:
        draw.reverse()
    bot, top = sorted([e + 0.039 * w.sense, y - 0.285 * w.sense])
    block(
        "Removable launch-arrow holder",
        (x - 0.156, bot, -0.111),
        (x + 0.156, top, -0.086),
        m["black"],
        0.018,
    )
    poly(
        "Actual brass arrow showing the allowed launch sense",
        draw,
        -0.118,
        -0.110,
        m["ivory"],
    )
    return {
        "tip": [x, e, -0.119],
        "tail": [x, y - 0.244 * w.sense, -0.119],
        "physically_removable": True,
    }


def start_fixture(w: World, m: Mats) -> Record:
    slab_paving(m, True)
    reg = window(True, m)
    d = w.large - w.small
    angle = atan2(d, w.span)
    ax = (cos(angle), 0, sin(angle))
    side = (sin(angle), 0, -cos(angle))
    p = tuple(-w.small * a for a in side)
    body, info = solid_frustum(w, p, ax, side, (0, 1, 0), m, inspection=True)
    mute_secondary(body)
    pieces = arrow(w, m)
    # In this exact pose the whole paint seam section is the low generator.
    true_small = Vector(p) + Vector(side) * w.small
    true_large = Vector(p) + Vector(ax) * w.span + Vector(side) * w.large
    if abs(true_small.z) > 1e-6 or abs(true_large.z) > 1e-6 or true_large.x < 0.9:
        raise ValueError("The painted cone is not genuinely on the launch plane.")
    sight = asin(SLIT[3] / w.small)
    if sight >= tau / SIDES or true_large.x < 2 * SLIT[2]:
        raise ValueError(
            "The physical inspection window could expose a changing contour."
        )
    return (
        reg
        | info
        | pieces
        | {
            "sense": w.sense,
            "actual_small_contact": list(true_small),
            "actual_large_contact": list(true_large),
            "seam_witness": [0.23, 0, 0],
            "slit": list(SLIT),
            "seam_optical_angular_guard_rad": tau / SIDES - sight,
            "fixed_end_to_aperture_m": true_large.x - SLIT[2],
            "direction_of_contact_ray": [1, 0, 0],
        }
    )


def floor_survey(w: World, m: Mats, dressed: bool) -> Record:
    slab_paving(m, False)
    reg = window(False, m)
    targets = {}
    for label, p in w.patches().items():
        # Flush contrasting paint disks on the terrace. Micro-offset prevents
        # coplanar raster artifacts and is well below the physical floor error.
        disk(
            "Full circular paint patch " + label,
            p.x,
            p.y,
            p.radius,
            0.002,
            0.0025,
            m[label],
            144,
        )
        text(label, p.x, p.y, 0.003, 0.156, m["ivory"])
        targets[label] = {
            "center": [p.x, p.y, 0.003],
            "rim": [p.x + p.radius, p.y, 0.003],
            "radius_m": p.radius,
        }
    gauge = ruler(-4.244, -0.94, 0.019, 1.0, 10, m)
    if dressed:
        block(
            "Yard rail margin away from any paint mark",
            (-4.92, -2.01, 0.017),
            (-4.79, 1.95, 0.13),
            m["wood"],
            0.026,
        )
        block(
            "Mason's spare marking tin behind grid",
            (-4.32, 1.72, 0.012),
            (-4.09, 1.89, 0.048),
            m["wood"],
            0.023,
        )
    return reg | {"patches": targets, "scale": gauge, "same_flat_datum": True}
