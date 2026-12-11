"""Construct the plate, practice gauges, and separate roller groups."""

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from .mesh import RGB, Scene, Vec3

TILES = (121, 124, 111)
GOLD = (183, 149, 66)
STONE = (159, 145, 122)
TEMPLATE = (145, 148, 135)
TRAY = (58, 81, 74)
MOUNT = (116, 94, 63)
STEEL = (116, 123, 111)
ROLLER = (70, 77, 74)
DRUM = (124, 146, 151)
INK = (51, 59, 51)
PALE = (249, 241, 218)
WOOD = (140, 105, 70)
SIDE_COLORS = {
    "west": (107, 134, 122),
    "south": (107, 134, 122),
    "right": (107, 134, 122),
    "top": (107, 134, 122),
}

CHART_Z = 0.600
MARKER = (32, 54, 61)


def chart_marks() -> dict[str, tuple[float, float]]:
    marks = {
        f"v:{side}:{tick}": (1.121 * side, tick * 0.1)
        for side in (-1, 1)
        for tick in (-6, -3, 0, 3, 6)
    }
    marks.update(
        {
            f"h:{side}:{tick}": (tick * 0.1, 0.801 * side)
            for side in (-1, 1)
            for tick in (-9, -6, -3, 0, 3, 6, 9)
        }
    )
    marks.update(
        {f"centerx:{tick}": (tick * 0.1, 0.026) for tick in (-9, -6, -3, 0, 3, 6, 9)}
    )
    marks.update({f"centery:{tick}": (0.023, tick * 0.1) for tick in (-6, -3, 3, 6)})
    return marks


def put_stone(
    scene: Scene,
    center: Vec3,
    half: tuple[float, float],
    color: RGB,
    chamfer: float,
) -> None:
    x, y, z = center
    a, b = half
    ring = [(-a, -b), (a, -b), (a, b), (-a + chamfer, b), (-a, b - chamfer)]
    low = [(x + u, y + v, z - 0.167) for u, v in ring]
    high = [(x + u, y + v, z + 0.167) for u, v in ring]
    scene.prism(low, high, color)


def plate(
    scene: Scene,
    xy: tuple[float, float],
    half: tuple[float, float],
    original: bool,
    chamfer: float,
) -> None:
    x, y = xy
    a, b = half
    scene.box((x, y, 0.12), (2 * a + 0.76, 2 * b + 0.79, 0.24), TRAY)
    scene.box((x, y, 0.234), (2 * a + 0.68, 2 * b + 0.71, 0.024), STEEL)
    scene.box((x, y, 0.250), (2 * a - 0.34, 2 * b - 0.34, 0.016), (78, 80, 70))
    put_stone(scene, (x, y, 0.425), half, STONE if original else TEMPLATE, chamfer)
    z = 0.594
    # Flush ruled brass edges retain signed placement in the matching practice blanks.
    for side in (-1.0, 1.0):
        scene.box((x + side * (a - 0.058), y - 0.025, z), (0.033, 1.455, 0.004), MOUNT)
        scene.box((x - 0.014, y + side * (b - 0.065), z), (2.07, 0.033, 0.004), MOUNT)
        for i in range(-7, 8):
            pos = i * 0.1
            sz = 0.056 if i == 0 else 0.042 if i % 5 == 0 else 0.025
            scene.box(
                (x + side * (a - 0.069), y + pos, z + 0.004), (sz, 0.008, 0.005), GOLD
            )
        for i in range(-10, 11):
            pos = i * 0.1
            sz = 0.056 if i == 0 else 0.042 if i % 5 == 0 else 0.025
            scene.box(
                (x + pos, y + side * (b - 0.075), z + 0.004), (0.008, sz, 0.005), GOLD
            )
    # A pair of scribed midlines is part of the physical measurement chart.
    scene.box((x, y, z), (2.09, 0.012, 0.004), (123, 117, 93))
    scene.box((x, y, z), (0.012, 1.48, 0.004), (123, 117, 93))
    scene.box((x + 0.74, y - 0.43, z + 0.012), (0.339, 0.084, 0.017), GOLD)
    for xx in (0.625, 0.855):
        scene.cylinder(
            (x + xx, y - 0.43, z + 0.019), (x + xx, y - 0.43, z + 0.025), 0.025, INK, 20
        )
    scene.box((x - 0.29, y + 0.43, z + 0.012), (0.072, 0.071, 0.018), GOLD)
    for key, (u, v) in chart_marks().items():
        scene.cylinder(
            (x + u, y + v, 0.595), (x + u, y + v, CHART_Z), 0.013, MARKER, 24
        )
    if original:
        scene.box(
            (x + 0.28, y + 0.19, z + 0.009), (0.026, 0.14, 0.011), (137, 126, 101)
        )
        scene.box(
            (x + 0.31, y + 0.255, z + 0.01), (0.079, 0.017, 0.01), (137, 126, 101)
        )


def pad(
    scene: Scene,
    origin: tuple[float, float],
    half: tuple[float, float],
    side: str,
    offset: float,
    radius: float,
) -> None:
    x, y = origin
    a, b = half
    if side in ("west", "right"):
        nx = -1 if side == "west" else 1
        p = (x + nx * (a + radius), y + offset)
        normal = (nx, 0.0)
        dims = (0.22, 0.285, 0.11)
        support = (0.32, 0.25, 0.15)
    else:
        ny = -1 if side == "south" else 1
        p = (x + offset, y + ny * (b + radius))
        normal = (0.0, ny)
        dims = (0.285, 0.22, 0.11)
        support = (0.25, 0.32, 0.15)
    px, py = p
    nx, ny = normal
    scene.box((px + 0.13 * nx, py + 0.13 * ny, 0.315), support, SIDE_COLORS[side])
    scene.box((px + 0.165 * nx, py + 0.165 * ny, 0.417), dims, MOUNT)
    scene.cylinder((px, py, 0.32), (px, py, 0.589), radius, ROLLER, 96)
    scene.cylinder((px, py, 0.589), (px, py, 0.592), radius - 0.011, DRUM, 48)
    scene.cylinder((px, py, 0.592), (px, py, 0.594), 0.067, GOLD, 36)
    scene.cylinder((px, py, 0.594), (px, py, 0.596), 0.041, INK, 12)
    scene.cylinder((px, py, 0.596), (px, py, CHART_Z), 0.027, PALE, 32)
    for sign in (-1, 1):
        sx, sy = px + 0.24 * nx + 0.082 * sign * ny, py + 0.24 * ny - 0.082 * sign * nx
        scene.cylinder((sx, sy, 0.49), (sx, sy, 0.509), 0.017, INK, 8)


def floor(scene: Scene) -> None:
    scene.box((4.4, 0.40, -0.05), (16.0, 17.0, 0.099), (97, 93, 76))
    random = np.random.default_rng(9762)
    for i in range(-6, 25):
        for j in range(-16, 17):
            radius = 3 * int(random.integers(-3, 4))
            scene.box(
                (i * 0.49, j * 0.49, -0.006),
                (0.482, 0.482, 0.018),
                tuple(n + radius for n in TILES),
            )
    # Yard wall and a sparse frame of service equipment outside the critical facts.
    scene.box((3.0, 8.08, 0.91), (15.2, 0.30, 1.82), (129, 130, 104))
    for x in (-2.5, 0.3, 3.2, 6.1, 9.0):
        scene.box((x, 7.90, 0.91), (0.13, 0.28, 1.81), WOOD)
    scene.box((-3.1, 2.45, 0.39), (0.57, 2.65, 0.78), (148, 143, 118))
    scene.box((-3.1, 2.46, 0.81), (0.61, 2.64, 0.093), STONE)
    for x, y in ((1.9, 2.7), (9.95, 6.62), (2.9, -3.5), (9.96, -6.27)):
        scene.box((x, y, 0.18), (0.49, 0.43, 0.35), WOOD)
        for k in (-1, 0, 1):
            scene.box((x + k * 0.152, y, 0.371), (0.13, 0.46, 0.034), MOUNT)


def dressed(scene: Scene) -> None:
    # Crates, kiln rejects, a rubber wedge rack and crates remain outside the contact lines.
    for x, y in ((3.28, 3.25), (11.7, 5.35), (2.9, -3.52), (11.4, -6.45)):
        scene.box((x, y, 0.18), (0.68, 0.53, 0.32), WOOD)
        for i in (-2, -1, 0, 1, 2):
            scene.box((x + 0.139 * i, y, 0.365), (0.124, 0.545, 0.055), (155, 119, 80))
        by = y - 0.265
        for i in (-1, 1):
            scene.box((x + 0.25 * i, by, 0.19), (0.062, 0.019, 0.33), MOUNT)
    for x, y in ((4.2, 7.1), (9.55, 7.26), (7.07, -6.72)):
        scene.box((x, y, 0.043), (0.75, 0.51, 0.08), (134, 129, 107))
        scene.box((x + 0.12, y - 0.02, 0.118), (0.35, 0.38, 0.082), (158, 148, 120))
        scene.box((x - 0.19, y + 0.03, 0.119), (0.20, 0.26, 0.076), (155, 150, 125))
    for x, y in ((10.36, 4.05), (4.0, -7.0)):
        for i in range(3):
            scene.box(
                (x + 0.009 * i, y, 0.035 + 0.07 * i),
                (0.44, 0.29, 0.067),
                (103, 105, 96),
            )


def fixture(
    world: Record, decorate: bool
) -> tuple[Scene, dict[str, Vec3], dict[str, Scene]]:
    scene = Scene()
    floor(scene)
    half = tuple(world["plate_half_extents_m"])
    chamfer = world["plate_corner_chamfer_m"]
    radius = world["roller_radius_m"]
    plate(scene, (0.0, 0.0), half, True, chamfer)
    letters = {}
    pad_groups = {"west": Scene(stable=False), "south": Scene(stable=False)}
    pad(pad_groups["west"], (0.0, 0.0), half, "west", world["old"]["west_y"], radius)
    pad(pad_groups["south"], (0.0, 0.0), half, "south", world["old"]["south_x"], radius)
    for letter, center in world["station_centers"].items():
        station = tuple(center)
        plate(scene, station, half, False, chamfer)
        pad_groups[letter] = Scene(stable=False)
        u, v = world["choices"][letter]
        pad(pad_groups[letter], station, half, "right", u, radius)
        pad(pad_groups[letter], station, half, "top", v, radius)
        x, y = station
        scene.box((x - 0.02, y - 0.216, 0.601), (0.356, 0.313, 0.018), INK)
        letters[letter] = (x - 0.02, y - 0.216, 0.611)
    if decorate:
        dressed(scene)
    return scene, letters, pad_groups


def visible_marks(world: Record, role: int) -> dict[str, Vec3]:
    targets = {}
    locations = (
        {"old": (0.0, 0.0)}
        if role in (1, 2)
        else {
            letter: world["station_centers"][letter]
            for letter in ("AB" if role == 3 else "CD")
        }
    )
    a, b = world["plate_half_extents_m"]
    r = world["roller_radius_m"]
    for letter, (x, y) in locations.items():
        targets.update(
            {
                f"{letter}:{k}": (x + u, y + v, CHART_Z)
                for k, (u, v) in chart_marks().items()
            }
        )
        if letter == "old":
            px, py = (
                (-a - r, world["old"]["west_y"])
                if role == 1
                else (world["old"]["south_x"], -b - r)
            )
            targets[f"{letter}:cap"] = (px, py, CHART_Z)
            nx, ny = (1.0, 0.0) if role == 1 else (0.0, 1.0)
            targets[f"{letter}:tangent"] = (px + nx * r, py + ny * r, 0.580)
        else:
            u, v = world["choices"][letter]
            targets.update(
                {
                    f"{letter}:right": (x + a + r, y + u, CHART_Z),
                    f"{letter}:top": (x + v, y + b + r, CHART_Z),
                    f"{letter}:right_tangent": (x + a, y + u, 0.580),
                    f"{letter}:top_tangent": (x + v, y + b, 0.580),
                }
            )
    return targets
