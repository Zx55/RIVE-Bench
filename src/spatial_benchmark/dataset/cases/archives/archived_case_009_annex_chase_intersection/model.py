"""Physical fixture, shaft, archive walls and six original view cues."""

import numpy as np

from .geometry import World, witness
from .mesh import RGB, Scene, Vec3

SAND = (152, 143, 126)
PLASTER = (185, 176, 155)
FLOOR = (164, 153, 132)
CONCRETE = (120, 127, 116)
SAGE = (117, 138, 124)
RULER = (45, 67, 59)
BRONZE = (185, 129, 72)
RUST = (179, 86, 56)
CREAM = (237, 222, 176)
INK = (43, 57, 50)
STEEL = (133, 152, 147)
SKY = (169, 181, 173)
GROUT = (92, 112, 102)
CHOICES = {
    "A": (163, 123, 66),
    "B": (74, 133, 156),
    "C": (168, 85, 64),
    "D": (120, 101, 155),
}


def shifted(c: RGB, n: int) -> RGB:
    return tuple(max(0, min(255, v + n)) for v in c)


def floor_grid(s: Scene, x0: float, x1: float, y0: float, y1: float, z: float) -> None:
    for x in np.arange(x0, x1, 0.50):
        for y in np.arange(y0, y1, 0.50):
            shade = round(8 * np.sin(3 * x + 4 * y) + 4 * np.cos(7 * x - 9 * y))
            s.box(
                (x + 0.246, y + 0.246, z - 0.026),
                (0.488, 0.488, 0.05),
                shifted(FLOOR, shade),
            )


def floor_ruler(
    s: Scene, tags: list, x0: float, x1: float, ycorner: float, level: float
) -> None:
    s.box(((x0 + x1) / 2, ycorner, level + 0.012), (x1 - x0, 0.1, 0.028), RULER)
    for x in np.arange(x0, x1 + 0.001, 0.5):
        whole = abs(x - round(x)) < 0.005
        s.box((x, ycorner - 0.020, level + 0.029), (0.021, 0.06, 0.009), CREAM)
        if whole:
            flat_tag(
                s,
                tags,
                x,
                ycorner - 0.19,
                level + 0.012,
                0.36,
                0.17,
                f"X {int(round(x))}",
                INK,
            )


def flat_tag(
    s: Scene,
    tags: list,
    x: float,
    y: float,
    z: float,
    w: float,
    h: float,
    text: str,
    color: RGB,
) -> None:
    s.box((x, y, z), (w, h, 0.018), color)
    tags.append(((x, y, z + 0.011), (1, 0, 0), (0, 1, 0), w - 0.024, h - 0.021, text))


def flap(
    s: Scene,
    tags: list,
    x: float,
    y: float,
    z: float,
    side: int,
    w: float,
    h: float,
    text: str,
    color: RGB = INK,
) -> None:
    s.box((x + 0.017 * side, y, z), (0.038, w, h), color)
    tags.append(
        ((x + 0.039 * side, y, z), (0, side, 0), (0, 0, 1), w - 0.059, h - 0.034, text)
    )


def rectangular_bays(
    s: Scene,
    station: float,
    facing: int,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    shade: RGB = PLASTER,
) -> None:
    # Painted concrete panels and flush square scale edges.
    s.box(
        (station - 0.055 * facing, (y0 + y1) / 2, (z0 + z1) / 2),
        (0.115, y1 - y0, z1 - z0),
        CONCRETE,
    )
    for y in np.arange(y0, y1, 0.5):
        for z in np.arange(z0, z1, 0.5):
            w = min(y1 - y, 0.496)
            h = min(z1 - z, 0.496)
            n = int(8 * np.sin(11 * y + 14 * z))
            s.box(
                (station + 0.012 * facing, y + w / 2, z + h / 2),
                (0.023, w, h),
                shifted(shade, n),
            )


def aperture(
    s: Scene, station: float, y: float, z: float, side: int, radius: float
) -> None:
    scene_x = station
    for a, b, r, c in (
        (0.023, 0.052, radius + 0.073, CONCRETE),
        (0.052, 0.082, radius + 0.039, STEEL),
        (0.082, 0.093, radius - 0.012, INK),
        (0.094, 0.107, radius - 0.051, SAGE),
    ):
        s.cylinder((scene_x + side * a, y, z), (scene_x + side * b, y, z), r, c, 60)
    s.cylinder(
        (station + side * 0.110, y, z),
        (station + side * 0.137, y, z),
        0.083,
        BRONZE,
        30,
    )
    s.cylinder(
        (station + side * 0.139, y, z), (station + side * 0.149, y, z), 0.034, CREAM, 24
    )
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        u, v = y + (radius + 0.033) * np.cos(a), z + (radius + 0.033) * np.sin(a)
        s.cylinder(
            (station + 0.113 * side, u, v),
            (station + 0.133 * side, u, v),
            0.027,
            BRONZE,
            10,
        )


def survey_wall(
    s: Scene,
    tags: list,
    station: float,
    side: int,
    high: float,
    centers: list,
    radius: float,
    room: str,
) -> None:
    rectangular_bays(s, station, side, -2, 5.5, 0, high)
    for y in (0, 1, 2, 3, 4):
        s.box((station + 0.031 * side, y, 0.078), (0.030, 0.073, 0.15), RULER)
        flap(s, tags, station + 0.029 * side, y, 0.236, side, 0.235, 0.15, f"Y {y}")
    for z in (0.5, 1, 2, 3):
        s.box((station + 0.034 * side, -0.52, z), (0.030, 0.11, 0.022), RULER)
        flap(s, tags, station + 0.021 * side, -0.76, z, side, 0.32, 0.15, f"Z {z:g}")
    flap(
        s,
        tags,
        station + 0.035 * side,
        1.51,
        4.12 if high > 4.3 else 3.62,
        side,
        1.48,
        0.222,
        room,
    )
    if side == -1:
        flap(
            s,
            tags,
            station + 0.022 * side,
            3.64,
            2.93,
            side,
            0.99,
            0.174,
            "BORE Ø 0.92 m",
            RULER,
        )
    for _, y, z in centers:
        aperture(s, station, y, z, side, 0.258)
    for y in (-1.70, 5.10):
        s.box((station, y, high / 2), (0.35, 0.24, high), STEEL)
        s.box((station + 0.183 * side, y, 0.20), (0.026, 0.29, 0.30), RUST)


FLOOR_CHARTS = {
    3: (0.0, ((3.5, -1.5), (5.5, -1.5), (4.5, 4.50), (5.5, 4.50))),
    4: (3.85, ((8.22, 0.33), (10.50, 0.33), (8.48, 5.14), (10.50, 5.14))),
    5: (0.0, ((0.30, 1.30), (1.77, 1.31), (0.45, 4.25), (1.86, 4.25))),
}
WALL_CHARTS = {
    1: (-0.137, ((0.0, 0.65), (3.85, 0.65), (0.0, 3.28), (3.85, 3.28))),
    2: (8.137, ((0.0, 0.65), (3.85, 0.65), (0.0, 3.28), (3.85, 3.28))),
    6: (2.909, ((1.00, 1.10), (2.50, 1.10), (1.00, 2.59), (2.50, 2.59))),
}
DATUM_BLUE = (54, 114, 168)
DATUM_YELLOW = (231, 183, 70)
FOOT_ORANGE = (205, 116, 45)
HEIGHT_GREEN = (35, 128, 88)


def guide_heights(z: float, base: float) -> tuple[float, float, float]:
    if base > 0:
        return (base + 0.316, base + 0.498, base + 0.682)
    if z < 1.2:
        return (0.25, 0.50, 1.0)
    return (0.50, 1.25, 2.75) if z < 3.15 else (0.50, 1.75, 3.50)


def floor_charts(s: Scene) -> None:
    for z, points in FLOOR_CHARTS.values():
        for n, (x, y) in enumerate(points):
            c = DATUM_YELLOW if n in (0, 3) else DATUM_BLUE
            s.cylinder((x, y, z + 0.002), (x, y, z + 0.016), 0.051, c, 24)
            s.cylinder((x, y, z + 0.016), (x, y, z + 0.020), 0.022, CREAM, 20)


def wall_charts(s: Scene) -> None:
    for role, (x, pairs) in WALL_CHARTS.items():
        side = -1 if role == 1 else 1
        for n, (y, z) in enumerate(pairs):
            c = DATUM_YELLOW if n in (0, 3) else DATUM_BLUE
            s.cylinder((x - 0.112 * side, y, z), (x + 0.007 * side, y, z), 0.052, c, 22)
            s.cylinder(
                (x + 0.008 * side, y, z), (x + 0.012 * side, y, z), 0.022, CREAM, 20
            )


def dressing(s: Scene) -> None:
    for x, y, z in (
        (-3.20, 4.80, 0.0),
        (4.65, 5.15, 0.0),
        (11.03, 5.21, 3.85),
        (1.91, 4.98, 0.0),
    ):
        s.box((x, y, z + 0.46), (0.73, 0.48, 0.92), shifted(CONCRETE, 9))
        for h in (0.22, 0.49, 0.75):
            s.box((x, y - 0.25, z + h), (0.63, 0.064, 0.177), SAGE)
            s.box((x, y - 0.293, z + h + 0.033), (0.18, 0.033, 0.030), STEEL)
    for x in (3.06, 5.59, 9.18, 11.07):
        for r in (0.049, 0.026):
            s.cylinder(
                (x, 5.29, 0.122), (x, 5.29, 3.63 if x < 8 else 4.83), r, STEEL, 14
            )
    for x, y, z in ((4.83, 4.82, 1.11), (10.85, 4.9, 4.10), (-0.68, 4.92, 0.80)):
        s.box((x, y, z), (0.63, 0.27, 0.039), SAND, 0.11)
        s.box((x - 0.08, y, z + 0.034), (0.30, 0.16, 0.037), PLASTER, -0.18)


def raised_marker(
    s: Scene, tags: list, xyz: Vec3, letter: str, base: float = 0
) -> None:
    x, y, z = xyz
    c = CHOICES[letter]
    s.box((x, y, base + 0.025), (0.39, 0.39, 0.046), INK)
    s.box((x, y, base + 0.066), (0.28, 0.28, 0.039), STEEL)
    s.cylinder(
        (x, y, base + 0.08),
        (x, y, max(z + 0.28, guide_heights(z, base)[-1] + 0.115)),
        0.038,
        STEEL,
        12,
    )
    step = 0.05 if base else 0.25
    for h in np.arange(base + step, z, step):
        s.cylinder(
            (x, y, h - 0.013),
            (x, y, h + 0.004),
            0.052,
            RULER if round(h * 4) % 4 else BRONZE,
            10,
        )
    dx0, dy0 = (0.287, 0.318) if base else (0.239, 0.239)
    for dx, dy in ((-dx0, -dy0), (dx0, -dy0), (-dx0, dy0), (dx0, dy0)):
        s.cylinder(
            (x + dx, y + dy, base + 0.004),
            (x + dx, y + dy, base + 0.018),
            0.031,
            FOOT_ORANGE,
            20,
        )
    for h in guide_heights(z, base):
        s.cylinder((x, y - 0.038, h), (x, y - 0.122, h), 0.036, HEIGHT_GREEN, 20)
        s.cylinder((x, y - 0.123, h), (x, y - 0.128, h), 0.016, CREAM, 16)
        s.box((x + 0.102, y - 0.058, h), (0.158, 0.046, 0.085), RULER)
        tags.append(
            ((x + 0.102, y - 0.084, h), (1, 0, 0), (0, 0, 1), 0.140, 0.067, f"{h:g}")
        )
    s.sphere((x, y, z), 0.092, c)
    s.cylinder((x, y - 0.058, z), (x, y - 0.128, z), 0.036, CREAM, 18)
    # The pale center of the ball denotes the marked center. Letter shows on both post tags.
    s.box((x, y - 0.060, z + 0.176), (0.31, 0.074, 0.188), c)
    tags.append(((x, y - 0.100, z + 0.176), (1, 0, 0), (0, 0, 1), 0.25, 0.139, letter))
    flat_tag(s, tags, x, y - 0.31, base + 0.009, 0.30, 0.16, letter, c)
    s.box((x, y + 0.46, base + 0.01), (0.076, 0.32, 0.017), c)


def inspection(s: Scene, tags: list, w: World) -> None:
    x, y, z = witness(w)
    # The measuring plug is flush with the section chart. Any exposed
    # continuation or departure angle of the actual bore is hidden.
    rectangular_bays(s, x, 1, 0.59, 2.74, 0.37, 3.65, SAND)
    s.box((x - 0.35, 1.67, 1.86), (0.64, 2.16, 2.88), PLASTER)
    for g in (1.0, 1.5, 2.0, 2.5):
        s.box((x + 0.032, g, 1.80), (0.028, 0.017, 2.07), RULER)
        flap(s, tags, x + 0.052, g, 0.968, 1, 0.27, 0.153, f"Y {g:g}", RULER)
    for h in (1.0, 1.5, 2.0, 2.5, 3.0):
        s.box((x + 0.031, 1.62, h), (0.031, 1.92, 0.018), RULER)
        flap(s, tags, x + 0.055, 0.744, h, 1, 0.271, 0.151, f"Z {h:g}", RULER)
    s.box((x + 0.041, y, z), (0.055, 0.34, 0.34), INK)
    s.cylinder((x + 0.071, y, z), (x + 0.091, y, z), 0.130, BRONZE, 42)
    s.cylinder((x + 0.092, y, z), (x + 0.113, y, z), 0.085, RUST, 42)
    s.cylinder((x + 0.114, y, z), (x + 0.121, y, z), 0.031, CREAM, 22)
    flap(s, tags, x + 0.047, 1.597, 2.876, 1, 1.53, 0.213, "X 2.8  |  AXIS GAUGE", INK)
    # The opposing hallway sight lines meet the solid return walls.
    s.box((x + 0.56, 0.614, 1.93), (1.20, 0.14, 3.16), STEEL)
    s.box((x + 0.56, 2.73, 1.93), (1.20, 0.14, 3.16), STEEL)
    for k in (-1, 1):
        s.box((x + 0.49, 1.67, 1.93 + k * 1.57), (1.066, 2.16, 0.10), RULER)


def room_objects(s: Scene) -> None:
    floor_grid(s, -8, 15, -6, 7, 0)
    for x in np.arange(-8, 15, 0.66):
        s.box(
            (x, 5.62, 2.40), (0.647, 0.17, 4.80), shifted(SAND, int(7 * np.cos(x * 3)))
        )
    for z in (0.18, 4.24, 4.77):
        s.box((3.3, 5.52, z), (23.1, 0.13, 0.096), STEEL)
    for x in (-4, -2.18, -0.22, 1.9, 3.5, 6.45, 8.3, 10.5, 12.8):
        s.box((x, 5.36, 2.31), (0.23, 0.26, 4.58), CONCRETE)
    for x, y, h in (
        (-2.7, 4.8, 0.46),
        (-4.4, -1.39, 0.32),
        (6.6, 4.84, 0.54),
        (2.25, 5.06, 0.5),
        (12.10, 4.80, 0.49),
    ):
        s.box((x, y, h / 2), (0.79, 0.55, h), STEEL, 0.22)
        s.box((x, y, h + 0.018), (0.83, 0.60, 0.036), CONCRETE, 0.22)
        for dx in (-0.22, 0.22):
            s.box((x + dx, y - 0.327, h * 0.63), (0.083, 0.035, 0.18), BRONZE)


def certify_west_partition(w: World, poles: list) -> dict:
    group = Scene()
    tags = []
    for p in poles:
        raised_marker(group, tags, tuple(p), "D", 0.0)
    points = [p for obj in group.surfaces for p in obj.vertices]
    for center, xx, yy, ww, hh, _ in tags:
        for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            points.append(
                tuple(
                    np.array(center)
                    + np.array(xx) * i * ww / 2
                    + np.array(yy) * j * hh / 2
                )
            )
    eye = np.array(w["cameras"][2]["eye"])
    p = np.array(points)
    s = (2.15 - eye[0]) / (p[:, 0] - eye[0])
    cut = eye + s[:, None] * (p - eye)
    ymin, zmin = cut.min(axis=0)[1:]
    ymax, zmax = cut.max(axis=0)[1:]
    if not (
        0 < float(s.min()) < float(s.max()) < 1
        and -4.35 < ymin < ymax < 5.48
        and 0.001 < zmin < zmax < 4.56
    ):
        raise ValueError(
            "A rehearsal D marker may be visible through the west partition."
        )
    return {
        "plane_x": 2.15,
        "hit_y": [float(ymin), float(ymax)],
        "hit_z": [float(zmin), float(zmax)],
        "vertex_count": len(points),
        "range_t": [float(s.min()), float(s.max())],
    }


def world_model(w: World, dressed: bool, role: int) -> tuple[Scene, list]:
    s = Scene()
    tags = []
    room_objects(s)
    r = w["inner_radius"]
    s.stable = False
    survey_wall(s, tags, 0.0, -1, 4.55, w["west_sockets"], r, "WEST ROOM   X 0")
    survey_wall(s, tags, 8.0, 1, 3.83, w["east_sockets"], r, "EAST ROOM   X 8")
    s.stable = True
    rectangular_bays(s, 8, 1, -4.32, -2, 0, 3.83)
    s.box((2.15, 0.564, 2.29), (0.13, 9.91, 4.58), CONCRETE)
    for yy in np.arange(-5.60, 5.60, 0.40):
        s.box((6.82, yy + 0.20, 2.29), (0.132, 0.404, 4.58), SAND)
    s.stable = False
    inspection(s, tags, w)
    s.stable = True

    floor_ruler(s, tags, 0, 8, -1.91, 0)
    floor_ruler(s, tags, 0, 2, 1.63, 0)
    for i in (4, 5):
        flat_tag(s, tags, i, 0.37, 0.011, 0.36, 0.17, f"X {i}", INK)
    for y in (-1, 0, 1, 2, 3, 4, 5):
        flat_tag(s, tags, 3.18, y, 0.013, 0.29, 0.156, f"Y {y}", RULER)
        flat_tag(s, tags, 0.20, y, 0.013, 0.29, 0.156, f"Y {y}", RULER)
    # The east inspection is below the leaning archive mezzanine.
    s.box((10.34, 1.05, 3.805), (4.685, 8.89, 0.065), STEEL)
    floor_grid(s, 8, 12.5, -3.5, 5.5, 3.85)
    floor_ruler(s, tags, 8, 12, 0.13, 3.851)
    flat_tag(s, tags, 10.21, 0.62, 3.855, 0.76, 0.23, "LOFT  Z 3.85", INK)
    for y in (1, 2, 3, 4, 5):
        flat_tag(s, tags, 8.24, y, 3.855, 0.286, 0.164, f"Y {y}", INK)
    floor_charts(s)
    wall_charts(s)
    if dressed:
        dressing(s)
    s.stable = False
    for key, points in w["trial_lines"].items():
        if role == 3 and key == "D":
            # A geometry-ray certificate covers every removed primitive and label.
            certify_west_partition(w, points)
            continue
        for x, y, z in points:
            platform = 3.85 if key == "C" and x >= 8.0 else 0.0
            raised_marker(s, tags, (x, y, z), key, platform)
    return s, tags


def locators(w: World, role: int) -> dict[str, Vec3]:
    points = {}
    if role in WALL_CHARTS:
        x, pairs = WALL_CHARTS[role]
        side = -1 if role == 1 else 1
        for i, (y, z) in enumerate(pairs):
            points[f"chart{i}"] = (x + 0.012 * side, y, z)
        if role in (1, 2):
            which = "west_sockets" if role == 1 else "east_sockets"
            station = 0 if role == 1 else 8
            for i, (_, y, z) in enumerate(w[which]):
                points[f"socket{i}"] = (station + 0.149 * side, y, z)
        else:
            _, y, z = witness(w)
            points["gauge"] = (2.921, y, z)
        return points
    z, coords = FLOOR_CHARTS[role]
    points.update({f"chart{i}": (x, y, z + 0.020) for i, (x, y) in enumerate(coords)})
    for letter in {3: "AB", 4: "C", 5: "D"}[role]:
        for j, (x, y, h) in enumerate(w["trial_lines"][letter]):
            id = f"{letter}{j}"
            base = z if letter == "C" and x >= 8 else 0.0
            dx0, dy0 = (0.287, 0.318) if base else (0.239, 0.239)
            for i, (dx, dy) in enumerate(
                ((-dx0, -dy0), (dx0, -dy0), (-dx0, dy0), (dx0, dy0))
            ):
                points[f"{id}_foot{i}"] = (x + dx, y + dy, base + 0.018)
            for i, h0 in enumerate(guide_heights(h, base)):
                points[f"{id}_height{i}"] = (x, y - 0.128, h0)
            points[f"{id}_head"] = (x, y - 0.128, h)
    return points
