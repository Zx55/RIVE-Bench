"""Build the geared harbor training exhibit and its independent wind repeater."""

from itertools import pairwise
from math import acos, atan2, cos, degrees, radians, sin

import numpy as np

from .geometry import World
from .mesh import RGB, Scene, unit

SKY = (159, 175, 169)
FLOOR = (147, 131, 100)
CEDAR = (149, 119, 81)
FRAME = (37, 56, 51)
FACE = (71, 94, 85)
PANEL = (46, 68, 63)
RIM = (161, 185, 165)
IRON = (45, 57, 59)
BRONZE = (168, 130, 77)
GOLD = (219, 174, 99)
RED = (197, 74, 47)
RUST = (136, 59, 46)
WHITE = (252, 244, 213)
BELT = (47, 52, 45)
SAGE = (160, 169, 126)
Tags = list[tuple[float, float, float, float, float, str, RGB]]


def vary(color: RGB, factor: int) -> RGB:
    return tuple(max(0, min(255, c + factor)) for c in color)


def ring_point(
    cx: float, cz: float, theta: float, r: float, y: float
) -> tuple[float, float, float]:
    a = radians(theta)
    return cx + r * sin(a), y, cz + r * cos(a)


def plate(
    scene: Scene,
    tags: Tags,
    x: float,
    y: float,
    z: float,
    w: float,
    h: float,
    label: str,
    color: RGB,
    letters: RGB = WHITE,
) -> None:
    scene.box((x, y, z), (w, 0.045, h), color)
    for sign in (-1, 1):
        scene.cylinder(
            (x + sign * (w / 2 - 0.027), y - 0.025, z),
            (x + sign * (w / 2 - 0.027), y - 0.032, z),
            0.014,
            RIM,
            10,
        )
    tags.append((x, y - 0.025, z, w - 0.092, h - 0.031, label, letters))


def bolt_chart(scene: Scene, x: float, z: float, y: float, radius: float) -> None:
    for bearing in (0, 90, 180, 270):
        bx, _, bz = ring_point(x, z, bearing, radius, y)
        axis_disk(scene, bx, bz, y + 0.018, y, 0.029, RIM)
        axis_disk(scene, bx, bz, y - 0.001, y - 0.005, 0.011, IRON)


def axis_disk(
    scene: Scene, x: float, z: float, rear: float, front: float, r: float, color: RGB
) -> None:
    scene.cylinder((x, rear, z), (x, front, z), r, color, 60)


def annulus(
    scene: Scene,
    x: float,
    z: float,
    y: float,
    rlo: float,
    rhi: float,
    start: float,
    stop: float,
    color: RGB,
) -> None:
    steps = np.linspace(start, stop, max(3, round((stop - start) / 5)))
    for a, b in pairwise(steps):
        scene.put_face(
            [
                ring_point(x, z, a, rlo, y),
                ring_point(x, z, a, rhi, y),
                ring_point(x, z, b, rhi, y),
                ring_point(x, z, b, rlo, y),
            ],
            color,
        )


def radial_mark(
    scene: Scene,
    x: float,
    z: float,
    y: float,
    theta: float,
    start: float,
    stop: float,
    radius: float,
    color: RGB,
) -> None:
    scene.cylinder(
        ring_point(x, z, theta, start, y),
        ring_point(x, z, theta, stop, y),
        radius,
        color,
        12,
    )


def pointer(
    scene: Scene, x: float, z: float, y: float, theta: float, length: float, color: RGB
) -> None:
    tip = np.array(ring_point(x, z, theta, length, y))
    side = np.array((cos(radians(theta)), 0, -sin(radians(theta))))
    back = np.array(ring_point(x, z, theta, -0.052, y))
    shoulder = np.array(ring_point(x, z, theta, length * 0.79, y))
    axis_disk(scene, x, z, y + 0.045, y + 0.005, 0.079, color)
    points = [
        back - 0.034 * side,
        shoulder - 0.034 * side,
        shoulder - 0.099 * side,
        tip,
        shoulder + 0.099 * side,
        shoulder + 0.034 * side,
        back + 0.034 * side,
    ]
    scene.put_face(points, color)
    # A shallow inlay is separated from the base face and cannot z-fight.
    offset = np.array((0, -0.002, 0))
    scene.put_face(
        [back + 0.003 * side + offset, tip + offset, back + 0.026 * side + offset],
        vary(color, 22),
    )


def shop(scene: Scene) -> None:
    scene.box((0, -3.1, -0.11), (29, 8.2, 0.22), FLOOR)
    for i in range(59):
        x = -14.5 + 0.49 * i
        for j in range(9):
            y = -0.45 - 0.91 * j
            scene.box(
                (x, y, 0.004),
                (0.472, 0.894, 0.009),
                vary(FLOOR, (7 * i + 11 * j) % 21 - 10),
            )
    for i in range(85):
        x = 0.29 * i - 11.9
        scene.box((x, 0.04, 1.98), (0.275, 0.16, 4.03), vary(CEDAR, (19 * i) % 24 - 12))
        z = 0.30 + (1.17 * i) % 3.44
        scene.box((x, -0.047, z), (0.19, 0.013, 0.013), vary(CEDAR, -19))
    for z in (0.32, 3.42, 3.93):
        scene.box((0, -0.049, z), (24.2, 0.14, 0.12), FRAME)
    for x in (-11.6, -8.25, -2.3, 2.5, 8.63, 11.69):
        scene.box((x, -0.013, 1.86), (0.18, 0.26, 3.72), FRAME)
        scene.box((x, -0.15, 0.21), (0.27, 0.04, 0.23), RIM)
        scene.box((x, -0.14, 3.12), (0.22, 0.037, 0.091), BRONZE)
    scene.box((0, 0.04, 3.82), (24.0, 1.7, 0.17), FRAME)
    scene.box((0, -0.2, 0.22), (23.8, 0.2, 0.09), WOOD_DARK)
    for i, (x, z) in enumerate(
        ((2.72, 0.8), (9.1, 0.87), (-8.89, 1.03), (-2.62, 0.67), (10.9, 0.33))
    ):
        scene.box((x, -0.31, z), (0.32, 0.20, 0.49), vary(CEDAR, -12 - 3 * i))
        scene.cylinder(
            (x - 0.10, -0.44, z + 0.14), (x + 0.10, -0.44, z + 0.14), 0.026, GOLD, 14
        )


WOOD_DARK = (105, 85, 65)


def outline_pulley(scene: Scene, x: float, z: float, r: float, cream: bool) -> None:
    axis_disk(scene, x, z, -0.074, -0.123, r, BRONZE if not cream else FRAME)
    axis_disk(scene, x, z, -0.124, -0.151, r - 0.023, GOLD if not cream else RIM)
    axis_disk(scene, x, z, -0.151, -0.163, r - 0.065, FRAME if not cream else FACE)
    axis_disk(scene, x, z, -0.164, -0.196, r * 0.19, GOLD if not cream else WHITE)
    for i in range(10):
        pt = ring_point(x, z, i * 36, r * 0.68, -0.170)
        scene.cylinder(pt, (pt[0], pt[1] - 0.014, pt[2]), 0.019, IRON, 14)


def transmission(
    scene: Scene,
    a: tuple[float, float],
    b: tuple[float, float],
    r1: float,
    r2: float,
    crossed: bool,
) -> None:
    p = np.array(a)
    q = np.array(b)
    vec = q - p
    axis_separation = np.linalg.norm(vec)
    along = vec / axis_separation
    sideways = np.array((-along[1], along[0]))
    # Equal outer normals give an open drive. Opposite normals give a crossed drive.
    sense = -1 if crossed else 1
    angle = acos((r1 - sense * r2) / axis_separation)
    ends = []
    for j, sign in enumerate((-1, 1)):
        normal = cos(angle) * along + sign * sin(angle) * sideways
        ends.append(normal)
        aa = p + normal * r1
        bb = q + sense * normal * r2
        y = -0.173 - (0.023 if crossed and j else 0)
        side = unit(np.array((bb[1] - aa[1], aa[0] - bb[0]))) * 0.035
        scene.put_face(
            [
                (aa[0] + side[0], y, aa[1] + side[1]),
                (bb[0] + side[0], y, bb[1] + side[1]),
                (bb[0] - side[0], y, bb[1] - side[1]),
                (aa[0] - side[0], y, aa[1] - side[1]),
            ],
            (48, 42, 32) if j else (64, 49, 30),
        )
        for direction in (-1, 1):
            v = 0.68 * direction * side
            scene.cylinder(
                (aa[0] + v[0], y - 0.005, aa[1] + v[1]),
                (bb[0] + v[0], y - 0.005, bb[1] + v[1]),
                0.008,
                (211, 173, 112) if j else (176, 139, 86),
                10,
            )

    for hub, radius, normals, away in (
        (p, r1, ends, -along),
        (q, r2, [sense * n for n in ends], along),
    ):
        a, b = [degrees(atan2(n[0], n[1])) % 360 for n in normals]
        through = degrees(atan2(away[0], away[1])) % 360
        if (through - a) % 360 > (b - a) % 360:
            a, b = b, a
        annulus(
            scene,
            hub[0],
            hub[1],
            -0.176,
            radius - 0.030,
            radius + 0.010,
            a,
            a + (b - a) % 360,
            (72, 55, 37),
        )


def dial(scene: Scene, tags: Tags, label: str, d: dict) -> None:
    x = d["x"]
    z = 2.01
    rate = d["cream_rate"]
    r = 0.30
    anchor = (x - 0.96, z - 1.00)
    outer = r * abs(rate)
    scene.box((x - 0.26, -0.064, 1.73), (2.42, 0.06, 2.74), PANEL)
    for j in (-1, 1):
        for h in (0.45, 3.0):
            scene.cylinder(
                (x - 0.26 + j * 1.16, -0.106, h),
                (x - 0.26 + j * 1.16, -0.120, h),
                0.03,
                RIM,
                13,
            )

    # The inner dial pulley and the lower input are physically linked.
    outline_pulley(scene, *anchor, outer, False)
    outline_pulley(scene, x, z, r, True)
    transmission(scene, anchor, (x, z), outer, r, rate < 0)
    annulus(scene, x, z, -0.144, 0.699, 0.737, 0, 360, RIM)
    for a in range(0, 360, 15):
        radial_mark(
            scene,
            x,
            z,
            -0.154,
            a,
            0.648 if a % 45 == 0 else 0.673,
            0.709,
            0.017 if a % 90 == 0 else 0.008,
            RIM,
        )
    bolt_chart(scene, x, z, -0.161, 0.789)
    pointer(scene, x, z, -0.268, d["cream_deg"], 0.615, WHITE)
    pointer(scene, x, z, -0.320, d["red_deg"], 0.721, RED)
    axis_disk(scene, x, z, -0.321, -0.357, 0.059, RUST)
    plate(scene, tags, x, -0.173, 2.929, 0.37, 0.269, label, IRON)
    plate(
        scene,
        tags,
        x + 0.52,
        -0.171,
        0.77,
        0.68,
        0.19,
        "1 : 1" if abs(rate) == 1 else "2 : 1",
        FRAME,
    )
    plate(scene, tags, x + 0.52, -0.162, 0.53, 0.76, 0.15, "INPUT : DIAL", FRAME, SAGE)


def crank(scene: Scene, tags: Tags, s: dict, progress: float) -> None:
    x, z = -1.153, 1.665
    start = s["start_deg"]
    stop = start + s["sweep_deg"]
    scene.box((x, -0.07, z), (2.05, 0.145, 2.38), PANEL)
    axis_disk(scene, x, z, -0.159, -0.183, 0.873, IRON)
    axis_disk(scene, x, z, -0.184, -0.205, 0.811, FRAME)
    annulus(scene, x, z, -0.211, 0.677, 0.729, 0, 360, RIM)
    annulus(scene, x, z, -0.218, 0.676, 0.729, start, stop, GOLD)
    for a in range(0, 360, 15):
        radial_mark(scene, x, z, -0.220, a, 0.594, 0.664, 0.014, WHITE)
    for a, col in ((start, RIM), (stop, RED)):
        u, y, v = ring_point(x, z, a, 0.729, -0.240)
        axis_disk(scene, u, v, y + 0.038, y - 0.034, 0.079, col)
        axis_disk(scene, u, v, y - 0.035, y - 0.047, 0.039, WHITE)
    bolt_chart(scene, x, z, -0.215, 0.822)
    arm = start + progress
    pointer(scene, x, z, -0.276, arm, 0.554, GOLD)
    xg, yg, zg = ring_point(x, z, arm, 0.529, -0.308)
    axis_disk(scene, xg, zg, yg + 0.035, yg - 0.138, 0.052, IRON)
    angle = start + min(46, s["sweep_deg"] / 2)
    points = [
        ring_point(x, z, angle + 8, 0.706, -0.243),
        ring_point(x, z, angle - 5, 0.643, -0.243),
        ring_point(x, z, angle - 5, 0.768, -0.243),
    ]
    scene.put_face(points, WHITE)
    plate(scene, tags, x, -0.151, z + 1.038, 1.24, 0.198, "CRANK STROKE", IRON)
    plate(scene, tags, x - 0.62, -0.255, z + 0.808, 0.51, 0.165, "START", FRAME)
    u, y, v = ring_point(x, z, stop, 0.97, -0.259)
    plate(scene, tags, u, y, v - 0.09, 0.48, 0.164, "STOP", RUST)


def witness_disk(
    scene: Scene, tags: Tags, s: dict, progress: float, optional: bool = False
) -> None:
    x, z = (10.17, 1.83) if optional else (1.40, 1.87)
    scene.box((x, -0.104, z), (1.55, 0.11, 1.93), FRAME)
    axis_disk(scene, x, z, -0.165, -0.196, 0.627, IRON)
    axis_disk(scene, x, z, -0.197, -0.218, 0.518, RIM if optional else RUST)
    axis_disk(scene, x, z, -0.219, -0.235, 0.447, FRAME)
    home = 13
    angle = home + (s["test_jog_deg"] if optional else progress * s["red_direction"])
    radial_mark(scene, x, z, -0.249, home, 0.539, 0.626, 0.023, WHITE)
    radial_mark(scene, x, z, -0.247, angle, 0.235, 0.484, 0.041, RED)
    axis_disk(scene, x, z, -0.235, -0.263, 0.108, GOLD)
    for a in (90, 180, 270):
        radial_mark(scene, x, z, -0.234, a, 0.555, 0.593, 0.014, RIM)
    plate(
        scene,
        tags,
        x,
        -0.173,
        z + 0.778,
        1.17,
        0.197,
        "WIND REPEATER" if optional else "RED TEST DRIVE",
        IRON,
    )
    plate(
        scene,
        tags,
        x,
        -0.177,
        z - 0.76,
        1.04,
        0.163,
        "CUP ANEMOMETER" if optional else "SCRIBE = START",
        IRON,
        SAGE,
    )
    if optional:
        scene.cylinder((x, -0.225, z + 0.945), (x, -0.225, 3.43), 0.043, RIM, 20)
        scene.cylinder(
            (x - 0.21, -0.252, z + 0.47), (x + 0.26, -0.252, z + 0.47), 0.018, IRON, 12
        )
        scene.box((x - 0.45, -0.18, 0.45), (0.38, 0.26, 0.48), WOOD_DARK)


def input_witness(scene: Scene, tags: Tags, progress: float) -> None:
    x, z = 0.456, 1.855
    scene.box((x, -0.142, z), (0.67, 0.07, 1.18), FRAME)
    axis_disk(scene, x, z, -0.189, -0.211, 0.314, IRON)
    axis_disk(scene, x, z, -0.212, -0.237, 0.263, BRONZE)
    axis_disk(scene, x, z, -0.238, -0.246, 0.226, FRAME)
    axis_disk(scene, x, z, -0.249, -0.256, 0.049, GOLD)
    radial_mark(scene, x, z, -0.248, 13, 0.275, 0.318, 0.016, WHITE)
    radial_mark(scene, x, z, -0.256, 13 + progress, 0.096, 0.235, 0.026, GOLD)
    plate(scene, tags, x, -0.193, z + 0.463, 0.59, 0.157, "CRANK INPUT", IRON)


def cable_dressing(scene: Scene) -> None:
    for sign in (-1, 1):
        points = [
            (sign * v, -0.116, z)
            for v, z in (
                (2.74, 0.64),
                (2.92, 0.70),
                (3.20, 0.76),
                (3.60, 0.76),
                (7.95, 0.76),
                (8.42, 0.76),
            )
        ]
        for a, b in pairwise(points):
            scene.cylinder(a, b, 0.035, BRONZE, 12)
        for x in (3.14, 5.55, 8.37):
            scene.box((sign * x, -0.151, 0.76), (0.079, 0.082, 0.16), FRAME)
    for x in (-2.72, 2.87, 8.98):
        for z in (0.91, 1.253, 1.596, 1.939, 2.282, 2.625):
            scene.cylinder((x, -0.115, z), (x, -0.146, z), 0.032, RIM, 13)


def details(scene: Scene) -> None:
    for x, z in ((-8.79, 0.28), (2.84, 0.27), (9.41, 0.18), (-2.58, 0.41)):
        scene.box((x, -0.32, z), (0.41, 0.47, 0.43), WOOD_DARK, 0.08)
        scene.box((x, -0.33, z + 0.219), (0.46, 0.50, 0.061), CEDAR, 0.08)
        for sign in (-1, 1):
            scene.box((x + sign * 0.14, -0.58, z + 0.19), (0.04, 0.07, 0.16), FRAME)
    for x, z in ((-8.50, 2.72), (2.74, 2.85), (9.13, 2.91)):
        scene.cylinder((x, -0.153, z), (x, -0.153, z - 0.58), 0.036, RIM, 13)
        scene.box((x, -0.115, z - 0.58), (0.178, 0.12, 0.28), FRAME)


def hidden_drive(scene: Scene, crossed: bool) -> None:
    # The cedar bulkhead hides these equal, mechanically linked sheaves.
    scene.box((0.918, 0.30, 1.863), (1.64, 0.43, 0.62), WOOD_DARK)
    for x in (0.456, 1.400):
        axis_disk(scene, x, 1.87, 0.42, 0.51, 0.225, BRONZE)
        axis_disk(scene, x, 1.87, 0.21, 0.50, 0.049, IRON)
    if crossed:
        for sign in (-1, 1):
            scene.cylinder(
                (0.456, 0.50, 1.87 + sign * 0.205),
                (1.4, 0.50 + (0.024 if sign < 0 else 0), 1.87 - sign * 0.205),
                0.020,
                BELT,
                12,
            )
    else:
        for sign in (-1, 1):
            scene.cylinder(
                (0.456, 0.50, 1.87 + sign * 0.225),
                (1.4, 0.50, 1.87 + sign * 0.225),
                0.020,
                BELT,
                12,
            )


def model(world: World, role: int, dressed: bool) -> tuple[Scene, Tags]:
    scene = Scene()
    tags = []
    shop(scene)
    cable_dressing(scene)
    if dressed:
        details(scene)
    drive = world["drive"]
    progress = drive["test_jog_deg"] if role == 4 else 0
    scene.stable = False
    hidden_drive(scene, drive["red_direction"] < 0)
    crank(scene, tags, drive, progress)
    for label, d in world["dials"].items():
        posed = d | {
            "red_deg": d["red_deg"] + progress * drive["red_direction"],
            "cream_deg": d["cream_deg"] + progress * d["cream_rate"],
        }
        dial(scene, tags, label, posed)
    witness_disk(scene, tags, drive, progress)
    input_witness(scene, tags, progress)
    scene.stable = True
    witness_disk(scene, tags, drive, 0, optional=True)
    return scene, tags
