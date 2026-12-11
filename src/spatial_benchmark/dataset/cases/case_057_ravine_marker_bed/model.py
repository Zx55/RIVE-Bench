"""Assemble stone faces, traces, dimensions and separate source-role groups."""

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from .mesh import RGB, Scene, Vec3

STONE = (148, 125, 97)
DARK = (62, 63, 57)
RUST = (184, 113, 59)
SAGE = (146, 160, 135)
QUARTZ = (227, 222, 203)
MOSS = (110, 123, 71)
SLATE = (89, 99, 96)
DUST = (171, 157, 124)
BRONZE = (162, 105, 61)
FLOOR = (153, 140, 114)
SKY = (156, 179, 176)
INK = (44, 50, 47)
LANDMARKS = {
    "A": (152, 111, 72),
    "B": (59, 125, 142),
    "C": (149, 71, 76),
    "D": (100, 112, 64),
}
SURVEY_MARKER = (44, 111, 127)


def elevate(z: float, w: dict) -> float:
    return w["raised_height_datum_m"] + w["axis_scale_z"] * z


def xyz(axis: str, fixed: float, u: float, z: float) -> Vec3:
    return (u, fixed, z) if axis == "x" else (fixed, u, z)


def face_quad(
    s: Scene,
    axis: str,
    fixed: float,
    a: float,
    b: float,
    za: float,
    zb: float,
    top_a: float,
    top_b: float,
    color: RGB,
    facing: int,
) -> None:
    points = [
        xyz(axis, fixed, a, za),
        xyz(axis, fixed, b, zb),
        xyz(axis, fixed, b, top_b),
        xyz(axis, fixed, a, top_a),
    ]
    flip = (axis == "x" and facing > 0) or (axis == "y" and facing < 0)
    s.put_face(points[::-1] if flip else points, color)


def tinted(rgb: RGB, tint: int) -> RGB:
    return tuple(max(0, min(255, k + tint)) for k in rgb)


def ridge(
    s: Scene,
    axis: str,
    fixed: float,
    forward: int,
    a: float,
    b: float,
    ceiling: float,
    depth: float,
    color: RGB,
    seed: int,
) -> None:
    noise = np.random.default_rng(seed)
    knots = np.linspace(a, b, 29)
    outline = np.minimum(ceiling, ceiling - 0.35 + 0.48 * noise.random(29))
    outline[0] -= 0.42
    outline[-1] -= 0.58
    back = fixed - forward * depth
    fractions = np.linspace(0, 1, 15)[None, :] + noise.uniform(
        -0.023, 0.023, size=(29, 15)
    )
    fractions[:, 0], fractions[:, -1] = 0, 1
    levels = outline[:, None] * fractions
    for k in range(len(knots) - 1):
        u, v = knots[k : k + 2]
        h, j = outline[k : k + 2]
        for layer in range(14):
            z1, z2 = levels[k, layer : layer + 2]
            z3, z4 = levels[k + 1, layer : layer + 2]
            points = [
                xyz(axis, fixed, u, z1),
                xyz(axis, fixed, v, z3),
                xyz(axis, fixed, v, z4),
                xyz(axis, fixed, u, z2),
            ]
            if (axis == "x" and forward > 0) or (axis == "y" and forward < 0):
                points.reverse()
            value = int(noise.integers(-3, 4)) + int(2 * np.sin(layer * 1.6))
            s.put_face(points, tinted(color, value))
            if noise.random() < 0.15 and layer > 0:
                p, q = points[0], points[1]
                mid = np.array(p) * 0.73 + np.array(q) * 0.27
                tip = mid + np.array((0, 0, 0.01))
                s.put_face([p, tuple(mid), tuple(tip)], tinted(color, value - 19))
        s.put_face(
            [
                xyz(axis, fixed, u, h),
                xyz(axis, back, u, h + 0.19),
                xyz(axis, back, v, j + 0.19),
                xyz(axis, fixed, v, j),
            ],
            tinted(color, -10),
        )
        face_quad(
            s,
            axis,
            back,
            u,
            v,
            -0.04,
            -0.04,
            h + 0.19,
            j + 0.19,
            tinted(color, -5),
            -forward,
        )
    for u, h in ((a, outline[0]), (b, outline[-1])):
        points = [
            xyz(axis, fixed, u, -0.03),
            xyz(axis, back, u, -0.03),
            xyz(axis, back, u, h + 0.19),
            xyz(axis, fixed, u, h),
        ]
        s.put_face(points, tinted(color, -18))


def alpine_band(
    s: Scene,
    axis: str,
    fixed: float,
    forward: int,
    k0: float,
    k1: float,
    slope: float,
    mid: float,
    layer: str,
    seed: int,
) -> None:
    rng = np.random.default_rng(seed)
    coords = np.linspace(k0, k1, 43)
    core = rng.uniform(0.075, 0.115, len(coords))
    lower = core + rng.uniform(0.055, 0.080, len(coords))
    upper = core + rng.uniform(0.057, 0.080, len(coords))
    palette = (RUST, SAGE) if layer == "lo" else (SAGE, RUST)
    for k in range(len(coords) - 1):
        u, v = coords[k : k + 2]
        h, j = mid + slope * u, mid + slope * v
        p, q = core[k : k + 2]
        pl, ql = lower[k : k + 2]
        pu, qu = upper[k : k + 2]
        tint = int(rng.integers(-4, 5))
        face_quad(
            s,
            axis,
            fixed,
            u,
            v,
            h - p,
            j - q,
            h + p,
            j + q,
            tinted(DARK, tint),
            forward,
        )
        face_quad(
            s,
            axis,
            fixed,
            u,
            v,
            h - pl,
            j - ql,
            h - p + 0.0004,
            j - q + 0.0004,
            tinted(palette[0], tint),
            forward,
        )
        face_quad(
            s,
            axis,
            fixed,
            u,
            v,
            h + p - 0.0004,
            j + q - 0.0004,
            h + pu,
            j + qu,
            tinted(palette[1], tint),
            forward,
        )
        if k % 7 == 1:
            face_quad(
                s,
                axis,
                fixed + 0.001 * forward,
                u,
                v,
                h - 0.036,
                j - 0.036,
                h - 0.031,
                j - 0.031,
                tinted(DARK, 19),
                forward,
            )


def silk_streak(
    s: Scene,
    axis: str,
    fixed: float,
    forward: int,
    samples: list[tuple[float, float]],
    thickness: float,
) -> None:
    for first, second in zip(samples, samples[1:]):
        u, z = first
        v, w = second
        face_quad(
            s,
            axis,
            fixed,
            u,
            v,
            z - thickness,
            w - thickness,
            z + thickness,
            w + thickness,
            QUARTZ,
            forward,
        )


def boulder(
    s: Scene, x: float, y: float, z: float, radius: float, h: float, seed: int
) -> None:
    rng = np.random.default_rng(seed)
    theta = np.linspace(0, 2 * np.pi, 8, endpoint=False) + 0.21
    spread = rng.uniform(0.75, 1.17, size=8) * radius
    side = np.array([np.cos(theta) * spread, np.sin(theta) * spread]).T
    base = [(x + xx, y + yy, z) for xx, yy in side]
    top = [
        (x + 0.69 * xx + 0.07 * radius, y + 0.69 * yy, z + h * rng.uniform(0.64, 1.13))
        for xx, yy in side
    ]
    s.put_face(top, tinted(STONE, int(rng.integers(-9, 14))))
    for k in range(len(base)):
        j = (k + 1) % len(base)
        s.put_face(
            [base[k], base[j], top[j], top[k]],
            tinted(STONE, int(rng.integers(-17, 12))),
        )


def vegetation(s: Scene, x: float, y: float, height: float, seed: int) -> None:
    rng = np.random.default_rng(seed)
    width = height * 0.43
    rings = [rng.uniform(0.4, 1.0, 6) for _ in range(4)]
    for j, bulk in enumerate(rings):
        z0 = height * j * 0.18
        for i, k in enumerate(bulk):
            phase = i * np.pi / 3 + j * 0.53
            px = x + np.cos(phase) * width * k
            py = y + np.sin(phase) * width * k
            c = tinted(MOSS, int(rng.integers(-17, 20)))
            s.put_face(
                [
                    (x, y, z0 + 0.065),
                    (px, py, z0 + 0.1),
                    (px * 0.985 + x * 0.015, py, z0 + 0.11 + height * 0.28),
                ],
                c,
            )
            s.put_face(
                [
                    (x, y, z0 + 0.065),
                    (px, py, z0 + 0.1),
                    (px + 0.067, py + 0.09, z0 + 0.11 + height * 0.18),
                ],
                tinted(c, 9),
            )


def landscape(s: Scene) -> None:
    s.box((3.3, 0.25, -0.145), (43, 34, 0.278), (116, 111, 86))
    rng = np.random.default_rng(4283)
    for x in range(-24, 41):
        for y in range(-23, 25):
            xx, yy = x * 0.50, y * 0.50
            # A maintained path surrounds the cut faces, with scree away from it.
            paved = (
                (abs(yy) <= 0.75 and xx < 7.8)
                or (abs(xx) <= 0.60 and -7.2 < yy < 8.7)
                or (yy >= -4.4 and yy < -3.2)
                or (5.5 < xx < 6.8)
            )
            tint = int(rng.integers(-10, 11))
            if paved:
                s.box((xx, yy, -0.009), (0.486, 0.486, 0.013), tinted(FLOOR, tint))
    for x in np.arange(-5.30, 6.91, 0.52):
        s.box((x, -0.13, 0.051), (0.487, 0.12, 0.095), (181, 136, 82))
    for y in np.arange(-5.72, 6.90, 0.52):
        s.box((0.13, y, 0.052), (0.12, 0.487, 0.095), (89, 130, 143))
    boulder(s, -0.19, -0.19, 0, 0.34, 0.16, 170)
    for i, (x, y, h) in enumerate(
        (
            (-5.7, 0.90, 0.55),
            (-4.85, -1.83, 0.33),
            (-1.8, -5.9, 0.45),
            (-6.1, 3.2, 0.57),
            (-1.02, 1.02, 0.55),
            (2.25, 2.13, 0.50),
            (4.15, 3.5, 0.56),
            (10.3, 3.2, 0.38),
            (8.0, 7.25, 0.68),
            (7.85, -4.4, 0.77),
            (14.78, -6.55, 0.61),
            (12.8, -8.25, 0.30),
            (4.3, -7.0, 0.43),
            (-2.4, 6.72, 0.57),
        )
    ):
        vegetation(s, x, y, h, 2223 + i)
    for i, (x, y, r, h) in enumerate(
        (
            (-5.55, -0.67, 0.39, 0.36),
            (-0.40, 0.78, 0.36, 0.54),
            (-5.17, -1.44, 0.26, 0.22),
            (-2.12, 6.5, 0.27, 0.24),
            (3.15, -4.35, 0.46, 0.39),
            (7.7, -5.5, 0.68, 0.55),
            (5.9, 6.71, 0.42, 0.33),
            (5.96, 0.18, 0.34, 0.54),
            (7.2, 0.68, 0.48, 0.54),
            (12.9, -8.3, 0.45, 0.30),
            (15.0, -6.89, 0.62, 0.28),
            (-6.46, 5.98, 0.67, 0.62),
        )
    ):
        boulder(s, x, y, 0, r, h, 738 + i)


def hills(s: Scene) -> None:
    # Raised silhouettes behind the photographed cuts continue into the same ravine.
    hillsides = [
        (-11.8, 8.9, 5.2, 4.9, 3.31, 533),
        (2.65, 10.7, 5.4, 4.7, 4.68, 537),
        (13.8, 8.9, 5.3, 3.7, 4.07, 543),
        (-11.9, -3.7, 3.2, 4.7, 2.27, 619),
        (5.2, -10.9, 4.5, 4.6, 3.42, 669),
        (13.9, -11.5, 4.3, 3.7, 3.11, 675),
    ]
    for x, y, rad_x, rad_y, peak, seed in hillsides:
        rng = np.random.default_rng(seed)
        angles = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        outside = [
            (x + rad_x * np.cos(t), y + rad_y * np.sin(t), -0.01) for t in angles
        ]
        inside = [
            (
                x + rad_x * 0.53 * np.cos(t) + 0.12,
                y + rad_y * 0.57 * np.sin(t),
                peak * rng.uniform(0.32, 0.73),
            )
            for t in angles
        ]
        summit = (x + 0.27, y - 0.52, peak)
        for index in range(len(outside)):
            end = (index + 1) % len(outside)
            col = (110, 114, 90) if index % 3 else (127, 120, 91)
            s.put_face(
                [outside[index], outside[end], inside[end], inside[index]],
                tinted(col, int(rng.integers(-9, 9))),
            )
            s.put_face(
                [inside[index], inside[end], summit],
                tinted(col, int(rng.integers(-11, 11))),
            )
    for x, y, r, h, k in (
        (-5.7, 0.66, 0.66, 0.62, 1020),
        (-0.73, 1.31, 0.55, 0.86, 1021),
        (0.48, 6.86, 0.52, 0.79, 1022),
        (6.92, -4.21, 0.66, 0.59, 1023),
        (5.95, 7.38, 0.60, 0.64, 1024),
        (6.06, -0.10, 0.50, 0.58, 1025),
        (11.76, -7.42, 0.70, 0.64, 1026),
        (15.21, -7.93, 0.42, 0.48, 1027),
    ):
        boulder(s, x, y, 0, r, h, k)


def stamp(
    s: Scene,
    tags: list[dict],
    axis: str,
    fixed: float,
    forward: int,
    u: float,
    z: float,
    value: str,
    rgb: RGB,
    width: float = 0.54,
    height: float = 0.20,
) -> None:
    base = xyz(axis, fixed + forward * 0.023, u, z)
    shape = (width, 0.034, height) if axis == "x" else (0.034, width, height)
    s.box(base, shape, rgb)
    tags.append(
        {
            "at": xyz(axis, fixed + forward * 0.043, u, z),
            "axis": axis,
            "sign": forward,
            "width": width * 0.85,
            "height": height * 0.82,
            "value": value,
        }
    )


# The two coordinates of a cut are its along-face station and its common elevation.
# Survey dots pin the printed station and the centers of its equal-height masonry courses.
FACES = {
    1: ("x", 0.0, -1, -5.33, -0.37, 5.23, 1.75, STONE, 122),
    2: ("y", 0.0, -1, 0.83, 6.18, 6.62, 1.70, (147, 128, 108), 148),
    4: ("x", -4.0, 1, 0.31, 7.01, 4.27, 0.78, (136, 125, 110), 954),
    5: ("y", 5.7, 1, 0.55, 6.93, 7.08, 0.69, (141, 128, 111), 2214),
}
SPINES = {
    1: (-5.0, -0.75, 8),
    2: (2.25, 5.75, 10),
    4: (0.50, 6.75, 7),
    5: (0.75, 6.75, 11),
}
SCOPE = {1: "Y 0", 2: "X 0", 4: "Y −4", 5: "X 5.7"}
SPECIMEN = ("x", -7.64, -1, 12.1, 15.31, 3.25, 0.72, (153, 135, 103), 5630)
SPUR = ("x", 0.026, -1, -0.67, 0.15, 4.91, 0.50, (151, 131, 103), 9331)


def parse_station(value: float) -> str:
    return f"{value:+.2f}".rstrip("0").rstrip(".")


def chart_marks(role: int) -> dict[str, Vec3]:
    axis, fixed, facing, origin, end, *_ = FACES[role]
    first, second, count = SPINES[role]
    marks = {}
    for col, u in enumerate((first, second)):
        for k in range(count):
            marks[f"pier:{col}:{k}"] = xyz(
                axis, fixed + facing * 0.020, u, (k + 0.5) * 0.5
            )
    for j in range(-9, 10):
        if origin + 0.22 < j < end - 0.23:
            marks[f"station:{j}"] = xyz(axis, fixed + facing * 0.020, float(j), 0.25)
    return marks


def chart_coordinates(role: int) -> dict[str, tuple[float, float]]:
    axis = FACES[role][0]
    return {
        k: (p[0] if axis == "x" else p[1], p[2]) for k, p in chart_marks(role).items()
    }


def curb_chart(s: Scene, tags: list[dict], role: int) -> None:
    axis, fixed, facing, origin, end, *_ = FACES[role]
    first, second, count = SPINES[role]
    axis_label = axis.upper()
    for name, (x, y, z) in chart_marks(role).items():
        if axis == "x":
            a = (x, y - facing * 0.014, z)
        else:
            a = (x - facing * 0.014, y, z)
        s.cylinder(a, (x, y, z), 0.028, SURVEY_MARKER, 24)
        station = float(name.split(":")[-1])
        if (
            name.startswith("station")
            and int(station) % 2 == 0
            and min(abs(station - first), abs(station - second)) > 0.53
        ):
            stamp(
                s,
                tags,
                axis,
                fixed,
                facing,
                station,
                0.12,
                f"{axis_label} {station:+.0f}",
                SLATE,
                0.57,
                0.185,
            )
    label_u = (origin + end) / 2
    stamp(s, tags, axis, fixed, facing, label_u, 0.64, SCOPE[role], INK, 0.79, 0.255)
    for u in (first, second):
        for k in range(count):
            z = (k + 0.5) * 0.50
            shade = 11 * (-1) ** k
            block = (0.34, 0.19, 0.476) if axis == "x" else (0.19, 0.34, 0.476)
            s.box(
                xyz(axis, fixed - facing * 0.091, u, z),
                block,
                tinted((151, 150, 131), shade),
            )
        slab = (0.46, 0.27, 0.081) if axis == "x" else (0.27, 0.46, 0.081)
        s.box(xyz(axis, fixed + facing * 0.048, u, 0.0405), slab, SLATE)
        stamp(
            s,
            tags,
            axis,
            fixed,
            facing,
            u,
            0.17,
            f"{axis_label} {parse_station(u)}",
            SLATE,
            0.72,
            0.177,
        )


def survey_marks(s: Scene, tags: list[dict], w: Record, group: str) -> None:
    p = w["probe_points"]
    for label in group:
        for x, y, v in p[label]:
            z = elevate(v, w)
            if label in "AB":
                axis, face, facing, tangent = "x", y, 1, x
            else:
                axis, face, facing, tangent = "y", x, 1, y
            a = xyz(axis, face + facing * 0.006, tangent, z)
            b = xyz(axis, face + facing * 0.025, tangent, z)
            s.cylinder(a, b, 0.122, LANDMARKS[label], 30)
            s.cylinder(
                b, xyz(axis, face + facing * 0.031, tangent, z), 0.050, QUARTZ, 28
            )
            stamp(
                s,
                tags,
                axis,
                face,
                facing,
                tangent,
                z + (0.210 if z < 0.53 else -0.207),
                label,
                INK,
                0.32,
                0.19,
            )


def dressed(s: Scene) -> None:
    rng = np.random.default_rng(234961)
    for index in range(145):
        x = float(rng.uniform(-11, 15))
        y = float(rng.uniform(-9, 10))
        if abs(x) < 0.75 or abs(y) < 0.66 or -4.75 < y < -3.15 or 5.5 < x < 6.9:
            continue
        r = float(rng.uniform(0.047, 0.175))
        boulder(s, x, y, -0.02, r, r * 0.57, 8120 + index)
    for i, (x, y, r, h) in enumerate(
        (
            (-6.0, 2.45, 0.81, 1.34),
            (-5.9, -1.29, 0.42, 0.57),
            (-0.82, 6.52, 0.63, 0.85),
            (7.34, 6.75, 0.71, 0.66),
            (5.94, -1.21, 0.31, 0.41),
            (15.3, -7.10, 0.63, 1.21),
            (11.93, -7.28, 0.69, 0.77),
            (0.05, -4.42, 0.61, 0.68),
            (7.53, -4.42, 0.77, 0.83),
        )
    ):
        boulder(s, x, y, -0.03, r, h, 4399 + i)
    for i, (x, y, h) in enumerate(
        (
            (-6.25, -0.78, 0.59),
            (-5.97, 1.22, 0.63),
            (-0.72, 6.6, 0.67),
            (2.21, 7.4, 0.9),
            (7.0, -0.9, 0.45),
            (7.29, -3.78, 0.72),
            (12.14, -7.95, 0.58),
            (15.4, -7.31, 0.53),
            (5.52, 7.89, 0.63),
            (8.41, 5.78, 0.96),
            (8.1, 1.1, 0.66),
        )
    ):
        vegetation(s, x, y, h, 8850 + i)


def triangles_for_blocking() -> list[tuple]:
    faces = [*FACES.values(), SPECIMEN, SPUR]
    bounds = []
    for axis, fixed, forward, u, v, height, depth, _, _ in faces:
        pitch = (v - u) / 28
        for normal in (fixed, fixed - forward * depth):
            # The two end knots recede by at most .58 m. On every interior
            # knot the minimum height is the crest minus .35 m.
            bounds.append((axis, normal, u, v, 0.0, height - 0.96))
            bounds.append((axis, normal, u + pitch, v - pitch, 0.0, height - 0.36))
    return bounds


def model(
    w: Record, props: bool
) -> tuple[Scene, list[Record], dict[int, tuple[Scene, list[Record]]]]:
    scene = Scene()
    tags = []
    landscape(scene)
    hills(scene)
    for row in FACES.values():
        ridge(scene, *row)
    ridge(scene, *SPECIMEN)
    ridge(scene, *SPUR)
    for role in FACES:
        curb_chart(scene, tags, role)
    for layer, h in (("lo", 1.07), ("hi", 2.28)):
        alpine_band(scene, "x", -7.652, -1, 12.32, 15.14, 0.04, h - 0.54, layer, 7181)
    if props:
        dressed(scene)

    groups = {role: (Scene(stable=False), []) for role in range(1, 6)}
    for layer in ("lo", "hi"):
        h = elevate(w["bed"][layer], w)
        alpine_band(
            groups[1][0],
            "x",
            -0.008,
            -1,
            -5.22,
            -0.47,
            w["axis_scale_z"] * w["bed"]["slope_x"],
            h,
            layer,
            531,
        )
        alpine_band(
            groups[2][0],
            "y",
            -0.008,
            -1,
            0.96,
            6.01,
            w["axis_scale_z"] * w["bed"]["slope_y"],
            h,
            layer,
            638,
        )
    h = (1.07 if w["selected_bed"] == "lo" else 2.28) + 0.04 * (13.73 - 13.5)
    silk_streak(
        groups[3][0],
        "x",
        -7.66,
        -1,
        [(13.0, h + 0.49), (13.29, h + 0.34), (13.56, h + 0.12), (13.73, h)],
        0.019,
    )
    silk_streak(
        groups[3][0],
        "x",
        -7.661,
        -1,
        [(13.48, h + 0.182), (13.66, h + 0.39), (14.02, h + 0.50)],
        0.017,
    )
    survey_marks(*groups[4], w, "AB")
    survey_marks(*groups[5], w, "CD")
    return scene, tags, groups


def visible_witnesses(w: Record, role: int) -> dict[str, Vec3]:
    if role == 3:
        out = {}
        for label, h in (("lo", 1.07), ("hi", 2.28)):
            for i, u in enumerate(
                (13.35, 13.5, 13.58, 13.65, 13.73, 13.8, 13.89, 14.0)
            ):
                out[f"sample:{label}:{i}"] = (u, -7.659, h + 0.04 * (u - 13.5))
        return out
    out = chart_marks(role)
    if role in (1, 2):
        coords = (
            (-4.75, -4.20, -3.65, -3.06, -2.63, -2.06, -1.5, -0.95)
            if role == 1
            else (
                2.50,
                2.86,
                3.25,
                3.62,
                4.03,
                4.4,
                4.86,
                5.40,
            )
        )
        axis, fixed, facing, *_ = FACES[role]
        slope = w["axis_scale_z"] * w["bed"]["slope_x" if role == 1 else "slope_y"]
        for letter in ("lo", "hi"):
            h = elevate(w["bed"][letter], w)
            for i, u in enumerate(coords):
                out[f"trace:{letter}:{i}"] = xyz(
                    axis, fixed + facing * 0.008, u, h + slope * u
                )
    else:
        for letter in "AB" if role == 4 else "CD":
            for i, (x, y, z) in enumerate(w["probe_points"][letter]):
                y += 0.031 if role == 4 else 0
                x += 0.031 if role == 5 else 0
                out[f"marker:{letter}:{i}"] = (x, y, elevate(z, w))
    return out
