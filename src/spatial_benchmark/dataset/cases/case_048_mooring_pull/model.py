"""Scale geometry and identity features shared by final quay photographs."""

from math import acos, atan2, cos, pi, sin

import numpy as np

from .geometry import at, sum_pull
from .mesh import RGB, Scene, Vec3, unit

ROPE = {"red": (171, 48, 41), "teal": (26, 121, 118)}
PAIRS = {
    "A": (160, 78, 46),
    "B": (64, 111, 150),
    "C": (109, 87, 125),
    "D": (71, 127, 88),
}
OAK = (131, 95, 61)
ALUMINUM = (168, 181, 175)
HARDWARE = (64, 75, 74)
DARK = (51, 63, 62)
IVORY = (204, 187, 147)
BRONZE = (173, 136, 67)
BLOCK = (172, 171, 158)
SKY = (152, 170, 168)
QUESTION = (
    "The red and teal cords hold the ring at rest against a third, hidden cord. "
    "All three pull horizontally and the ring has no other horizontal force on it. "
    "The colored cords run freely over fixed guides to the pictured hanging blocks, "
    "which all have the same weight. The overhead cleat survey shows the ring in the "
    "same position with the divider and colored cords removed. Fit only the cleats for "
    "the pair being tested. If the hidden cord keeps "
    "its pull, which cleat pairs could hold the ring there with both replacement "
    "cords pulling? Select all that apply. One or more may be correct."
)


def background(scene: Scene) -> None:
    rng = np.random.default_rng(723)
    scene.box((0, 3.7, -0.055), (14.5, 15.2, 0.104), (87, 98, 92))
    pitch = 0.65
    for i in range(-10, 11):
        for j in range(-5, 18):
            x, y = i * pitch + 0.05, j * pitch + 0.13
            tone = rng.integers(-9, 9)
            face = tuple(int(c + tone) for c in (153, 152, 139))
            scene.box((x, y, -0.015), (pitch - 0.013, pitch - 0.013, 0.03), face)

    for x in (-6.12, 6.12):
        for y in (-2.6, -0.6, 1.4, 3.4, 5.4, 7.4, 9.4):
            scene.box((x, y, 0.52), (0.085, 0.12, 1.06), HARDWARE)
        scene.box((x, 3.4, 1.06), (0.12, 13.0, 0.085), OAK)
        scene.box((x, 3.4, 0.54), (0.05, 13.0, 0.052), HARDWARE)
        scene.box((x, 3.4, 0.23), (0.05, 13.0, 0.045), HARDWARE)

    scene.box((0, 11.15, -0.13), (16.6, 0.65, 0.30), HARDWARE)
    scene.box((0, 16.0, -0.24), (35, 9.0, 0.11), (82, 122, 117))
    for x in (-5, -2.5, 0, 2.5, 5):
        scene.box((x, 10.91, 0.73), (0.09, 0.12, 1.47), HARDWARE)
    for z in (0.68, 1.42):
        scene.box((0, 10.91, z), (12.4, 0.085, 0.075), ALUMINUM)
    for i in range(7):
        scene.box((-5.05 + i * 0.16, 7.65, 0.10), (0.071, 0.67, 0.20), OAK)
    scene.box((-4.56, 7.65, 0.395), (1.18, 0.62, 0.076), IVORY)
    for x in (-5.00, -4.14):
        scene.box((x, 7.64, 0.18), (0.10, 0.54, 0.37), HARDWARE)


def central_guard(scene: Scene, option_stage: bool, world: dict) -> None:
    scene.box((0, -1.51, 0.995), (4.59, 2.92, 0.095), HARDWARE)
    scene.box((0, -2.936, 0.511), (4.55, 0.072, 1.01), DARK)
    for x in (-2.26, 2.26):
        scene.box((x, -1.49, 0.51), (0.076, 2.92, 1.00), DARK)
    for x in (-1.26, 1.26):
        scene.box((x, -0.036, 0.515), (2.08, 0.073, 0.99), DARK)
    scene.box((0, 0.167, 1.068), (1.19, 1.20, 0.104), ALUMINUM)
    scene.cylinder((0, 0, 1.118), (0, 0, 1.169), 0.139, HARDWARE, 32)
    scene.cylinder((0, 0, 1.168), (0, 0, 1.184), 0.102, BRONZE, 32)
    scene.cylinder((0, 0, 1.185), (0, 0, 1.193), 0.029, DARK, 20)
    for x in (-1.91, 1.92):
        scene.box((x, -1.43, 1.047), (0.085, 2.77, 0.016), ALUMINUM)
        for y in (-2.20, -0.71):
            scene.cylinder((x, y, 1.055), (x, y, 1.068), 0.028, DARK, 14)

    for x, kind, y, depth in (
        (-1.72, "teal", 0.965, (0.106, 0.201, 0.012)),
        (1.72, "red", 0.911, (0.201, 0.106, 0.012)),
    ):
        scene.box((x, y, 0.007), depth, ROPE[kind])

    if not option_stage:
        scene.stable = False
        pull = unit(np.array(sum_pull(world)))
        z = world["origin"][2]
        segment(
            scene,
            (-0.012 * pull[0], -0.012 * pull[1], z),
            (-1.82 * pull[0], -1.82 * pull[1], z),
            DARK,
            0.022,
        )
        scene.stable = True
        scene.box((0, 3.25, 1.13), (0.075, 5.49, 2.28), IVORY)
        scene.box((0, -0.328, 1.656), (0.075, 1.65, 1.23), IVORY)
        for y in (0.69, 1.32, 2.64, 3.96, 5.25, 5.95):
            scene.box((0, y, 1.13), (0.11, 0.084, 2.30), OAK)
        scene.box((0, -1.13, 1.664), (0.103, 0.086, 1.263), OAK)
        for z in (0.10, 1.10, 2.24):
            scene.box((0, 3.25, z), (0.102, 5.49, 0.055), OAK)
        scene.box((0, -0.34, 2.242), (0.102, 1.63, 0.052), OAK)

    for x in (-0.27, 0.27):
        scene.cylinder((x, -0.158, 1.122), (x, -0.158, 1.135), 0.025, DARK, 12)


def station_architecture(scene: Scene, name: str, xy: list[float], count: int) -> None:
    x, y = xy
    for sgn in (-1, 1):
        xx = x + sgn * 0.455
        scene.box((xx, y, 0.663), (0.14, 0.72, 1.33), HARDWARE)
        scene.box((xx, y - 0.015, 0.063), (0.27, 0.88, 0.111), HARDWARE)
    scene.box((x, y - 0.315, 0.651), (0.81, 0.103, 1.23), (96, 107, 104))
    scene.box((x, y, 1.264), (1.05, 0.80, 0.15), ALUMINUM)
    scene.box((x, y, 0.042), (0.77, 0.58, 0.068), DARK)
    for by in (-0.355, 0.355):
        scene.box((x, y + by, 1.092), (0.82, 0.039, 0.048), IVORY)
        if name == "red":
            scene.box((x, y + by, 1.186), (0.82, 0.039, 0.048), IVORY)
    if name == "red":
        scene.box((x - 0.39, y, 1.349), (0.084, 0.76, 0.022), IVORY)
        scene.box((x + 0.39, y, 1.349), (0.084, 0.76, 0.022), IVORY)
    else:
        scene.box((x, y, 1.349), (0.084, 0.76, 0.022), IVORY)

    spool_y = y - 0.14
    scene.cylinder(
        (x - 0.073, spool_y, 1.045), (x + 0.073, spool_y, 1.045), 0.129, HARDWARE
    )
    scene.cylinder((x, y + 0.063, 1.115), (x, y + 0.063, 0.731), 0.027, ROPE[name])
    for k in range(count):
        z = 0.67 - 0.144 * k
        scene.box((x, y + 0.06, z), (0.435, 0.31, 0.125), BLOCK)
        scene.box((x, y + 0.221, z), (0.134, 0.015, 0.036), HARDWARE)
        for xx in (x - 0.165, x + 0.165):
            scene.box((xx, y + 0.219, z), (0.031, 0.025, 0.066), ALUMINUM)
    if count == 2:
        scene.box((x, y + 0.218, 0.598), (0.052, 0.025, 0.057), BRONZE)
    scene.cylinder((x, y + 0.32, 0.741), (x, y + 0.32, 0.767), 0.015, HARDWARE)


def segment(scene: Scene, a: Vec3, b: Vec3, tint: RGB, radius: float) -> None:
    scene.cylinder(a, b, radius, tint, 24)


def rope_geometry(scene: Scene, world: dict, name: str) -> None:
    info = world["guides"][name]
    entry = np.array(at(info["angle"], info["radius"]))
    direction = np.array(at(info["angle"]))
    normal = np.array((-direction[1], direction[0]))
    tx, ty = world["winch_locations"][name]
    final = np.array((tx, ty - 0.418))
    sign = (
        1
        if direction[0] * (final[1] - entry[1]) - direction[1] * (final[0] - entry[0])
        > 0
        else -1
    )
    offset = 0.112
    center = entry + sign * offset * normal
    gx, gy = center
    z = world["origin"][2]
    scene.box((gx, gy, 0.05), (0.24, 0.20, 0.09), HARDWARE)
    scene.cylinder((gx, gy, 0.093), (gx, gy, z - 0.064), 0.063, ALUMINUM)
    scene.cylinder((gx, gy, z - 0.051), (gx, gy, z + 0.052), offset - 0.018, DARK)
    scene.cylinder((gx, gy, z + 0.053), (gx, gy, z + 0.065), 0.063, ALUMINUM)
    dx, dy = at(info["angle"], 0.079)
    segment(scene, (dx, dy, z), (*entry, z), ROPE[name], 0.018)
    a = atan2(entry[1] - gy, entry[0] - gx)
    target = final - center
    beta = atan2(target[1], target[0]) - sign * acos(offset / np.linalg.norm(target))
    sweep = (sign * (beta - a)) % (2 * pi)
    if sweep > pi:
        raise ValueError("The cord would wrap behind its fixed guide.")
    points = [
        center
        + offset
        * np.array((cos(a + sign * sweep * i / 16), sin(a + sign * sweep * i / 16)))
        for i in range(17)
    ]
    for start, end in zip(points[:-1], points[1:], strict=True):
        segment(scene, (*start, z), (*end, z), ROPE[name], 0.018)
    segment(scene, (*points[-1], z), (*final, z), ROPE[name], 0.018)
    scene.cylinder((tx, ty - 0.351, z), (tx, ty - 0.425, z), 0.041, DARK, 24)


def build_pair(scene: Scene, xy: tuple[float, float], color: RGB) -> None:
    x, y = xy
    scene.cylinder((x, y, 0.001), (x, y, 0.043), 0.135, DARK, 28)
    scene.cylinder((x, y, 0.043), (x, y, 0.900), 0.061, HARDWARE, 22)
    scene.cylinder((x, y, 0.898), (x, y, 0.939), 0.111, color, 28)
    scene.cylinder((x, y, 0.941), (x, y, 0.949), 0.063, (44, 51, 52), 25)
    scene.cylinder((x, y, 0.950), (x, y, 0.961), 0.046, ALUMINUM, 20)


def rear_screen(scene: Scene, world: dict) -> None:
    w, e = sorted(tower[0] for tower in world["winch_locations"].values())
    for left, right in ((-6.05, w - 0.43), (w + 0.43, e - 0.43), (e + 0.43, 6.05)):
        width = right - left
        x = (left + right) / 2
        scene.box((x, 5.76, 0.945), (width, 0.113, 1.896), (97, 115, 115))
        for stud in (left + 0.044, x, right - 0.044):
            scene.box((stud, 5.775, 0.972), (0.078, 0.125, 1.946), ALUMINUM)
        for z in (0.11, 0.98, 1.891):
            scene.box((x, 5.824, z), (width, 0.042, 0.078), HARDWARE)


def fixture(world: dict, role: str) -> tuple[Scene, dict[str, tuple[str, Vec3]]]:
    scene = Scene()
    background(scene)
    option_stage = role == "04"
    central_guard(scene, option_stage, world)
    rear_screen(scene, world)
    for name, xy in world["winch_locations"].items():
        scene.stable = False
        station_architecture(scene, name, xy, world["blocks"][name])
        scene.stable = True
        if not option_stage:
            scene.stable = False
            rope_geometry(scene, world, name)
            scene.stable = True
    labels = {}
    if option_stage:
        for letter, pair in world["cleat_pairs"].items():
            for i, (angle, radius) in enumerate(pair):
                xy = at(angle, radius)
                scene.stable = False
                build_pair(scene, xy, PAIRS[letter])
                scene.stable = True
                dx, dy = at(angle, 0.165)
                scene.box(
                    (xy[0] + dx, xy[1] + dy, 0.906),
                    (0.158, 0.140, 0.027),
                    PAIRS[letter],
                )
                labels[f"{letter}{i}"] = (letter, (xy[0] + dx, xy[1] + dy, 0.922))
    return scene, labels
