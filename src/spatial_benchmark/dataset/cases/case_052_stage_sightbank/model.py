"""Construct the scenic role rigs and their shared tiled workshop floor."""

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from .mesh import RGB, Scene, Vec3

Labels = dict[str, tuple[str, Vec3]]

RED = (180, 54, 49)
TEAL = (41, 125, 143)
BRONZE = (182, 130, 56)
STEEL = (144, 153, 151)
SLATE = (67, 79, 80)
PINE = (156, 116, 77)
INK = (45, 55, 57)
WHITE = (219, 210, 180)
SKY = (170, 178, 164)
TILE = (153, 149, 134)
PAIRS = {
    "A": (138, 76, 25),
    "B": (23, 82, 67),
    "C": (111, 47, 73),
    "D": (55, 71, 137),
}
FASTENER = (223, 209, 153)
HARDWARE = (91, 100, 94)


def floor_and_venue(scene: Scene, w: Record) -> Labels:
    scene.box((0, 2.7, -0.047), (20.5, 20.0, 0.089), (85, 87, 79))
    pitch = w["floor_grid"]["pitch"]
    a, b = w["floor_grid"]["zero"]
    rng = np.random.default_rng(431)
    for i in range(-19, 20):
        for j in range(-15, 25):
            tint = 3 * int(rng.integers(-3, 3))
            panel = tuple(c + tint for c in TILE)
            scene.box(
                (a + (i + 0.5) * pitch, b + (j + 0.5) * pitch, -0.010),
                (pitch - 0.012, pitch - 0.012, 0.020),
                panel,
            )
    d = w["chart_datums"]
    tags = {}
    for row in range(-15, 24):
        y = d["cross_y"] + row * pitch
        scene.box((d["cross_x"], y, 0.003), (0.075, 0.5, 0.003), (66, 111, 125))
        if row % 2 or not -12 <= row <= 22:
            continue
        ink = (147, 117, 60) if row == 0 else (89, 107, 78) if row == 8 else SLATE
        for col in range(-18, 19):
            x = d["cross_x"] + col * pitch
            if row in (0, 8):
                scene.box((x, y, 0.004), (0.5, 0.072, 0.003), ink)
            if col % 3:
                continue
            scene.box((x, y, 0.006), (0.250, 0.182, 0.003), ink)
            tags[f"floor_{row}_{col}"] = (str(row), (x, y, 0.009))
    # Matte scenic walls stay at the outer borders of the work pad.
    for x in (-9.8, 9.8):
        scene.box((x, 2.3, 1.58), (0.15, 18.6, 3.16), (127, 137, 120))
        scene.box((x, 2.3, 0.20), (0.18, 18.6, 0.40), SLATE)
        for y in range(-5, 12, 2):
            scene.box((x, y, 1.6), (0.20, 0.095, 3.20), PINE)
    scene.box((0, 12.15, 1.35), (19.5, 0.13, 2.69), (138, 146, 133))
    for x in (-7.0, -3.5, 0, 3.5, 7.0):
        scene.box((x, 12.09, 1.4), (0.12, 0.105, 2.80), PINE)
    scene.box((0, 12.04, 0.23), (19.3, 0.08, 0.44), SLATE)
    return tags


def upright(scene: Scene, x: float, y: float, cap: float, ticks: bool = True) -> None:
    scene.box((x, y, 0.008), (0.355, 0.308, 0.011), (83, 87, 79))
    for dx in (-0.148, 0.148):
        for dy in (-0.122, 0.122):
            scene.cylinder(
                (x + dx, y + dy, 0.014), (x + dx, y + dy, 0.019), 0.014, FASTENER, 16
            )
    scene.box((x, y, 0.051), (0.24, 0.20, 0.090), SLATE)
    scene.box((x, y, cap / 2), (0.078, 0.082, cap), STEEL)
    scene.box((x, y, cap + 0.01), (0.092, 0.094, 0.023), INK)
    if ticks:
        for s in range(1, int(cap * 2) + 1):
            z = s * 0.5
            scene.box((x, y, z), (0.086, 0.090, 0.044), WHITE if s % 2 else SLATE)


def rod(scene: Scene, a: Vec3, b: Vec3, color: RGB, r: float = 0.037) -> None:
    scene.cylinder(a, b, r, color, 22)


def stripes(scene: Scene, w: Record) -> None:
    scene.stable = False
    for name, color in (("red", RED), ("blue", TEAL)):
        chart = w["stripes"][name]
        for (a, b), (coordinate, z) in zip(
            chart["extents"], chart["planes"], strict=True
        ):
            if name == "red":
                p, q = (a, coordinate, z), (b, coordinate, z)
                scene.box(((a + b) / 2, coordinate, z), (b - a, 0.089, 0.076), color)
            else:
                p, q = (coordinate, a, z), (coordinate, b, z)
                scene.box((coordinate, (a + b) / 2, z), (0.091, b - a, 0.076), color)
            for x, y, zz in (p, q):
                upright(scene, x, y, zz + 0.135)
                scene.cylinder((x, y, zz + 0.13), (x, y, zz + 0.152), 0.045, color, 20)
    scene.stable = True


def height_gauge(scene: Scene, w: Record) -> None:
    x, y = w["height_stand"]
    z = w["height"]
    scene.box((x, y, 0.057), (0.42, 0.39, 0.109), SLATE)
    scene.box((x, y, 1.25), (0.16, 0.155, 2.50), STEEL)
    for k in range(1, 25):
        h = k * 0.1
        s = 0.022 if k % 5 else 0.040
        length = 0.085 if k % 5 else 0.171
        scene.box((x, y - 0.079, h), (length, 0.012, s), SLATE if k % 5 else INK)
        scene.box((x + 0.080, y, h), (0.012, length, s), SLATE if k % 5 else INK)
    scene.stable = False
    scene.box((x + 0.096, y - 0.065, z), (0.048, 0.238, 0.102), BRONZE)
    scene.box((x + 0.125, y - 0.065, z), (0.016, 0.112, 0.012), INK)
    scene.cylinder(
        (x + 0.132, y - 0.065, z), (x + 0.142, y - 0.065, z), 0.026, WHITE, 24
    )
    scene.stable = True
    scene.box((x, y, 2.516), (0.178, 0.172, 0.034), SLATE)
    # The folding setup square consists of two matching half-metre panels.
    yy = y + 0.41
    scene.box((x + 0.25, yy, 0.011), (0.5, 0.5, 0.020), SLATE)
    scene.box((x, yy, 0.250), (0.020, 0.5, 0.5), SLATE)
    for j in (-1, 1):
        for k in (-1, 1):
            c = (192, 178, 130) if j == k else (104, 116, 109)
            scene.box(
                (x + 0.25 + j * 0.116, yy + k * 0.116, 0.024), (0.230, 0.230, 0.006), c
            )
            scene.box(
                (x + 0.013, yy + k * 0.116, 0.250 + j * 0.116), (0.006, 0.230, 0.230), c
            )


def stage_rods(scene: Scene, w: Record) -> Labels:
    tags = {}
    for letter, row in w["pairs"].items():
        x0, x1, y, z = row["front"]
        p, q = (x0, y, z), (x1, y, z)
        a, b, v, r, s = row["back"]
        j, k = (a, v, r), (b, v, s)
        for pos, (first, second) in enumerate(((p, q), (j, k))):
            scene.stable = not (pos == 1 and letter in "BD")
            color = PAIRS[letter]
            rod(scene, first, second, color, 0.038)
            for center in (first, second):
                x, depth, z = center
                upright(scene, x, depth, z + 0.136)
                scene.cylinder(
                    (x, depth, z + 0.154), (x, depth, z + 0.168), 0.024, FASTENER, 24
                )
                scene.cylinder(
                    (x, depth, z + 0.135), (x, depth, z + 0.164), 0.062, color, 24
                )
            for vis, end in enumerate((first, second)):
                x, depth, z = end
                # The face-up labels sit above the rod and clear the post cap.
                at = (x, depth - 0.114, z + 0.162)
                scene.box((at[0], at[1], at[2] - 0.014), (0.211, 0.189, 0.024), color)
                tags[f"{letter}_{pos}_{vis}"] = (letter, at)
    scene.stable = True
    return tags


def blocking_panels(scene: Scene) -> None:
    # A return screen stays wholly southeast of the calibration sight rays.
    scene.box((4.52, -1.49, 1.52), (4.91, 0.079, 3.04), (115, 128, 114))
    scene.box((4.52, -1.49, 3.054), (4.92, 0.104, 0.051), PINE)
    for x in (2.09, 4.5, 6.95):
        scene.box((x, -1.47, 1.53), (0.087, 0.10, 3.06), PINE)
    scene.box((2.255, -2.15, 1.625), (0.081, 2.32, 3.25), (115, 128, 114))
    scene.box((2.255, -2.15, 3.26), (0.098, 2.33, 0.039), PINE)
    scene.box((5.5, -3.94, 1.11), (5.30, 0.083, 2.22), (110, 121, 106))
    scene.box((5.5, -3.94, 2.238), (5.31, 0.105, 0.051), PINE)


def venue_dressing(scene: Scene) -> None:
    # Wall service conduit and orderly stock lie outside the working court.
    scene.box((0, -7.5, 2.4), (19.7, 0.118, 4.8), (143, 150, 144))
    scene.box((0, -7.42, 0.21), (19.6, 0.07, 0.42), SLATE)
    for x in (-7.5, -2.5, 2.5, 7.5):
        scene.box((x, -7.4, 2.43), (0.10, 0.08, 4.85), PINE)
    for x in (-9.70, 9.70):
        scene.cylinder((x, -6.2, 2.08), (x, 11.8, 2.08), 0.023, HARDWARE)
        for y in (-4.6, 1.36, 7.5, 10.8):
            scene.box((x, y, 2.08), (0.118, 0.19, 0.21), HARDWARE)
    for x in (-8.25, 8.25):
        scene.box((x, 10.71, 0.48), (1.20, 1.01, 0.09), PINE)
        for dx in (-0.47, 0.47):
            for y in (10.32, 11.09):
                scene.box((x + dx, y, 0.24), (0.093, 0.092, 0.49), INK)
        for layer in range(3):
            scene.box(
                (x, 10.68, 0.57 + 0.045 * layer), (1.11, 0.70, 0.037), (141, 122, 90)
            )
        scene.box((x + 0.25, 10.61, 0.76), (0.42, 0.32, 0.22), SLATE)
        scene.box((x + 0.25, 10.61, 0.88), (0.45, 0.35, 0.044), HARDWARE)
    for x in (-8.8, 8.8):
        for k in range(4):
            scene.box(
                (x + 0.115 * k, 11.90, 0.72 + 0.1 * k),
                (0.095, 0.17, 1.40 + 0.2 * k),
                PINE,
            )
    for x in (3.40, 5.82, 6.62):
        scene.box((x, -1.431, 0.12), (0.140, 0.18, 0.23), PINE)
    for k in range(3):
        scene.box((7.66 + 0.12 * k, -3.875, 0.72), (0.096, 0.16, 1.42), PINE)
    scene.box((7.45, -5.65, 0.31), (0.91, 0.56, 0.60), (99, 110, 114))
    scene.box((7.45, -5.65, 0.62), (0.96, 0.60, 0.055), STEEL)
    scene.box((7.45, -5.66, 0.68), (0.30, 0.10, 0.042), INK)


def fixture(world: Record, dressed: bool) -> tuple[Scene, Labels]:
    scene = Scene()
    tags = floor_and_venue(scene, world)
    stripes(scene, world)
    height_gauge(scene, world)
    tags.update(stage_rods(scene, world))
    blocking_panels(scene)
    if dressed:
        venue_dressing(scene)
    return scene, tags
