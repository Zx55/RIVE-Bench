"""Native point lighting, fixed aperture post, and stepped tape deck photographs."""

from math import pi

import bpy

from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer

WOOD = (0.39, 0.26, 0.16)
STEEL = (0.23, 0.33, 0.35)
WARM = (0.74, 0.68, 0.47)
TAPE = (TEAL, RUST, PURPLE, AMBER)


def rulers(s, marks, xs, ys, cross, *, split_deck=False):
    for u in range(xs[0], xs[1] + 1):
        s.box(
            f"Axis X tick {u}",
            (u, cross[1], 0.065),
            (0.025, 0.17, 0.016),
            BONE,
            lit=True,
        )
        s.text(str(u), (u, cross[1] - 0.19, 0.059), 0.13)
    for v in range(ys[0], ys[1] + 1):
        s.box(
            f"Axis Y tick {v}",
            (cross[0], v, 0.065),
            (0.17, 0.021, 0.016),
            BONE,
            lit=True,
        )
        s.text(str(v), (cross[0] + 0.19, v, 0.056), 0.13)
    for d, (keys, borders) in enumerate(zip((xs, ys), ("x", "y"), strict=True)):
        for i, (k, c) in enumerate(zip(keys, (BLUE, AMBER), strict=True)):
            x, y = (k, cross[1]) if d == 0 else (cross[0], k)
            p = (x, y, 1.237 if split_deck and x >= 10 else 0.097)
            name = f"{borders}{i}"
            s.rod(name, p, 0.077, 0.019, c, lit=True)
            marks[name] = p


def point_light(s, x):
    data = bpy.data.lights.new("Fitted point projector source", "POINT")
    data.energy = 5300
    data.shadow_soft_size = 0.003
    obj = bpy.data.objects.new(data.name, data)
    s.scene.collection.objects.link(obj)
    obj.location = (x, 0, 5.0)


def card(s, w):
    # Study the real cast footprint. The camera is between the mask and the card.
    x = w["lamp"] / 1000
    point_light(s, x)
    s.scene.world.color = (0.028, 0.028, 0.028)
    s.box(
        "Optical white removable card",
        (4.035, 0, 3.3),
        (0.7e-1, 5.98, 3.14),
        (0.53, 0.58, 0.52),
    )
    for y in (-3.66, 3.66):
        s.box(f"Opaque aperture mask {y}", (2.0, y, 3.06), (0.012, 5.0, 6.12), CHARCOAL)
    s.box(
        "Calibration witness ruler beneath the print",
        (3.984, 0, 1.82),
        (0.04, 5.7, 0.11),
        STEEL,
    )
    marks = {}
    for name, y, col in (("reg0", -2.65, BLUE), ("reg1", 2.65, AMBER)):
        p = (3.94, y, 1.82)
        s.rod(name, p, 0.085, 0.016, col, wall=True, lit=True)
        marks[name] = p
    for y in (-2, -1, 0, 1, 2):
        s.box(
            f"Visible card tick {y}",
            (3.952, y, 1.80),
            (0.016, 0.013, 0.093),
            BONE,
            lit=True,
        )
        s.text(str(y), (3.934, y, 1.64), 0.156, BONE)
        s.scene.objects[f"Painted {y}"].rotation_euler = (pi / 2, 0, -pi / 2)
    marks["read"] = (4.0, 0, 3.20)
    return s.wall_camera(3.56, 0, 3.22, 6.90, "Bright witness on fitted card"), marks


def hardware(s, w):
    s.bench(-2, 6, -3, 3)
    marks = {}
    rulers(s, marks, (-2, 5), (-2, 2), (4.77, -2.12))
    for name, x in (("g", 2.0), ("k", 4.0)):
        s.box(f"Structured mount {name}", (x, 0, 0.086), (0.06, 5.2, 0.11), WOOD)
        for m, y, col in (("lo", -1.16, TEAL), ("hi", 1.16, RUST)):
            if name != "g":
                continue
            p = (x, y, 0.165)
            s.rod(m, p, 0.073, 0.017, col, lit=True)
            marks[m] = p
        p = (x, -1.76, 0.141)
        s.rod(name, p, 0.090, 0.021, PURPLE if name == "g" else TEAL, lit=True)
        marks[name] = p
        s.text("Gobo" if name == "g" else "Test card", (x + 0.26, 2.46, 0.046), 0.23)
    for name, x, shade in (("s0", -1.4, BLUE), ("s1", 0.0, AMBER)):
        s.box(
            f"Fitted point-lamp socket {name}", (x, 0, 0.107), (0.35, 0.41, 0.20), STEEL
        )
        p = (x, 0, 0.229)
        s.rod(name, p, 0.088, 0.018, shade, lit=True)
        s.text("Lamp socket", (x + 0.17, 0.48, 0.037), 0.17)
        marks[name] = p
    return s.plan_camera(1.47, 0.12, 10.23, "Fixed gobo and card planes"), marks


def solid_deck(s):
    s.bench(7, 13, -6, 6)
    s.box(
        "Raised half of gallery deck",
        (11.5, 0, 0.59),
        (3.0, 11.8, 1.18),
        (0.38, 0.41, 0.38),
    )
    for i in range(-5, 6):
        s.box(
            f"Raised deck tile seam {i}", (11.5, i, 1.181), (3.0, 0.015, 0.005), STEEL
        )
    for x in (8, 9, 10, 11, 12):
        z = 0.02 if x < 10 else 1.204
        s.text(str(x), (x, -5.63, z), 0.197, CHARCOAL)
    for i in range(8):
        s.box(
            f"Upper background cabinet {i}",
            (7.35 + i * 0.69, 5.67, 1.65),
            (0.55, 0.42, 0.92),
            WOOD,
        )
    s.box("Fold riser tread", (9.94, 0, 0.09), (0.11, 11.6, 0.17), STEEL)


def face_tape(s, name, a, b, col):
    # Each true tape has a uniform indicated transverse width of 0.06.
    ax, ay, az = a
    bx, by, bz = b
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(
        [
            (ax, ay - 0.03, az),
            (ax, ay + 0.03, az),
            (bx, by + 0.03, bz),
            (bx, by - 0.03, bz),
        ],
        [],
        [(0, 1, 2, 3)],
    )
    tape = bpy.data.objects.new(name, mesh)
    s.scene.collection.objects.link(tape)
    tape.data.materials.append(s.surface(col, True))


def terraces(s, w):
    solid_deck(s)
    marks = {}
    rulers(s, marks, (8, 12), (-5, 5), (12.72, -5.42), split_deck=True)
    for c, path, col in zip("ABCD", w["paths"], TAPE, strict=True):
        points = [(x / 1000, y / 1000, 1.194 if x >= 10000 else 0.029) for x, y in path]
        for j, p in enumerate(points):
            name = f"{c}{j}"
            q = (p[0], p[1], p[2] + 0.028)
            s.rod(name, q, 0.083, 0.017, col, lit=True)
            s.text(c, (p[0] - 0.24, p[1] + 0.14, p[2] + 0.018), 0.154)
            marks[name] = q
        for j, (a, b) in enumerate(zip(points, points[1:])):
            if a[0] < 10 < b[0]:
                yy = a[1] + (b[1] - a[1]) * (10 - a[0]) / (b[0] - a[0])
                left = (9.995, yy, a[2])
                right = (9.995, yy, b[2])
                for k, (u, v) in enumerate(((a, left), (left, right), (right, b))):
                    face_tape(s, f"Tape {c} segment {j}-{k}", u, v, col)
            elif a[0] == b[0]:
                # A real in-plane transverse turn, flat across the first platform.
                s.box(
                    f"Tape {c} transverse segment",
                    (a[0], (a[1] + b[1]) / 2, a[2]),
                    (0.06, abs(b[1] - a[1]), 0.014),
                    col,
                    lit=True,
                )
            else:
                face_tape(s, f"Tape {c} segment {j}", a, b, col)
    return s.plan_camera(10.02, 0, 18.2, "Complete physical tape paths"), marks


def post(s, w):
    s.bench(3, 7, -1, 4)
    marks = {}
    rulers(s, marks, (4, 6), (0, 3), (6.68, -0.52))
    near, far, lo, hi = [u / 1000 for u in w["post"]]
    s.box(
        "Opaque finite post",
        ((near + far) / 2, (lo + hi) / 2, 2.12),
        (far - near, hi - lo, 4.24),
        CHARCOAL,
    )
    for key, x, y, col in (
        ("near", near, lo + 0.22, BLUE),
        ("far", far, hi - 0.22, AMBER),
        ("lo", (near + far) / 2, lo, TEAL),
        ("hi", (near + far) / 2, hi, RUST),
    ):
        p = (x, y, 4.30 if key in ("near", "far") else 4.29)
        s.rod(key, p, 0.053, 0.012, col, lit=True)
        marks[key] = p
    s.text("OPAQUE POST", (5.05, 2.16, 0.037), 0.18)
    return s.plan_camera(5.07, 1.21, 7.2, "Opaque post survey"), marks


def fixture(s, w, role):
    if role < 5:
        return (card, hardware, terraces, post)[role - 1](s, w)
    s.bench(-1, 5, -2, 4)
    s.box("Unplugged projector crate", (2.18, 1.12, 0.54), (2.47, 1.50, 1.06), WOOD)
    s.rod("Capped spare projector", (2.18, 1.16, 1.22), 0.36, 0.28, STEEL)
    s.text("SPARE", (2.18, 0.58, 1.105), 0.21)
    return s.direct_panel(
        (0.6, -4.5, 5.2), (2.03, 1.12, 0.62), 5.8, "Isolated spare fixture"
    ), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        fixture,
        {v: answer(w) for v, w in plan["worlds"].items()},
    )
