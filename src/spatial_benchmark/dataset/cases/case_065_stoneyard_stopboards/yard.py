"""Watertight yard enclosures, individually blocked sills and the reversible bypass."""

from collections.abc import Sequence

from bpy.types import Object

from spatial_benchmark.dataset.authoring.spec import Record

from .forms import Mats, box, mesh, plate, text
from .geometry import RIM_CM, World

RIM = RIM_CM / 100
MAIN_CREST = 0.28
PORT_X = {"K": 7.5, "L": 12.5, "R": 17.5}
WALL_WIDTH = 0.32
LOWER_DATUM = 0.0


def sheltered(obj: Object, enclosed: bool) -> None:
    if enclosed:
        obj.visible_shadow = False
        obj.visible_glossy = False
        obj.visible_diffuse = False
        obj.visible_transmission = False
        obj.visible_volume_scatter = False


def ground(m: Mats, extent: tuple[float, float, float, float]) -> None:
    x, y, u, v = extent
    box("Firm gravel ground", (x, y, -0.38), (u, v, -0.098), m["ground"], 0.01)
    for i in range(int(x) - 1, int(u), 3):
        for j in range(int(y) - 1, int(v), 2):
            xo = i + ((j // 2) % 2) * 0.67
            box(
                "Reused flagstone paver",
                (xo, j, -0.112),
                (xo + 2.94, j + 1.94, -0.059),
                m["yard"],
                0.03,
            )


def stone(name: str, x: float, y: float, X: float, Y: float, h: float, m: Mats) -> None:
    if X <= x or Y <= y:
        return
    box(name, (x, y, -0.12), (X, Y, h - 0.067), m["stone"], 0.009)
    crown = h + (0.004 if Y - y > X - x else 0)
    box(
        "Chiseled top stone edge",
        (x - 0.012, y - 0.013, h - 0.071),
        (X + 0.012, Y + 0.012, crown),
        m["cap"],
        0.012,
    )


def wall_x(
    x: float,
    start: float,
    end: float,
    gaps: Sequence[tuple[float, float, float]],
    m: Mats,
    hidden: int | None = None,
) -> None:
    half = WALL_WIDTH / 2
    for i, (p, q, h) in enumerate(gaps):
        stone("Stone side pier", x - half, start, x + half, p, RIM, m)
        part = box(
            "Actual solid transverse weir sill",
            (x - half - 0.012, p, -0.12),
            (x + half + 0.012, q, h),
            m["brass"],
            0.004,
        )
        sheltered(part, i == hidden)
        start = q
    stone("Stone side pier", x - half, start, x + half, end, RIM, m)


def wall_y(
    y: float,
    start: float,
    end: float,
    gaps: Sequence[tuple[float, float, float]],
    m: Mats,
    hidden: int | None = None,
) -> None:
    half = WALL_WIDTH / 2
    for i, (p, q, h) in enumerate(gaps):
        stone("Stone side pier", start, y - half, p, y + half, RIM, m)
        part = box(
            "Actual solid longitudinal weir sill",
            (p, y - half - 0.012, -0.12),
            (q, y + half + 0.012, h),
            m["brass"],
            0.004,
        )
        sheltered(part, i == hidden)
        start = q
    stone("Stone side pier", start, y - half, end, y + half, RIM, m)


def basin(k: str, x: float, y: float, X: float, Y: float, m: Mats) -> None:
    box("Impermeable stone basin bottom", (x, y, -0.13), (X, Y, 0.12), m[k], 0.013)
    for i in range(5):
        for j in range(5):
            a, b = x + i * (X - x) / 5, y + j * (Y - y) / 5
            u, v = x + (i + 1) * (X - x) / 5, y + (j + 1) * (Y - y) / 5
            box(
                "Dyed and sealed inlaid basin flag",
                (a + 0.02, b + 0.02, 0.119),
                (u - 0.02, v - 0.02, 0.148),
                m[k],
                0.007,
            )


def entrance(
    label: str,
    location: tuple[float, float],
    sleeves: list[tuple[float, float]],
    m: Mats,
) -> None:
    for x, y in sleeves:
        box(
            "Fitted single-channel stop-board jamb",
            (x - 0.055, y - 0.057, 0.28),
            (x + 0.055, y + 0.057, 1.30),
            m["metal"],
            0.009,
        )
        box(
            "Dark slot where the stop-board seats",
            (x - 0.029, y - 0.060, 0.295),
            (x + 0.029, y - 0.057, 1.30),
            m["black"],
            0,
        )
    plate(label, (*location, 1.303), m, size=0.36)


def staff(
    x: float,
    y: float,
    crest: float,
    m: Mats,
    mouth: tuple[float, float],
    hidden: bool = False,
) -> Record:
    box(
        "Fastened dark elevation staff",
        (x - 0.137, y - 0.039, 0),
        (x + 0.50, y + 0.034, 1.272),
        m["black"],
        0.008,
    )
    marks = []
    for n in range(0, 121, 10):
        height = LOWER_DATUM + n * 0.01
        width = 0.184 if n % 20 == 0 else 0.105
        box(
            "White or brass height staff mark",
            (x - width / 2, y - 0.062, height - 0.015),
            (x + width / 2, y - 0.039, height + 0.015),
            m["datum" if n == 0 else "cream"],
            0.002,
        )
        if n % 40 == 0:
            text(
                "Embossed staff level in centimetres",
                str(n),
                (x + 0.286, y - 0.068, height + 0.003),
                0.195,
                m["cream"],
                vertical=True,
            )
            marks.append([x, y - 0.062, height])
    # This indicator has the same elevation as the actual gold stone spill lip.
    # A short hardware arm contacts the required block, along a fixed section.
    arm = box(
        "Sill-contacting horizontal staff pin",
        (min(x, mouth[0]) - 0.013, min(y, mouth[1]) - 0.018, crest - 0.010),
        (max(x, mouth[0]) + 0.013, max(y, mouth[1]) + 0.018, crest),
        m["brass"],
        0.003,
    )
    marker = box(
        "Orange face of the sill pointer",
        (x - 0.075, y - 0.068, crest - 0.020),
        (x + 0.075, y - 0.061, crest + 0.018),
        m["tip"],
        0.002,
    )
    sheltered(arm, hidden)
    sheltered(marker, hidden)
    return {
        "ruler": marks,
        "lip": [x, y - 0.070, crest],
        "crest_true_cm": round(crest * 100),
    }


def surroundings(m: Mats, dressed: bool) -> None:
    ground(m, (-3, -6, 25, 13))
    if not dressed:
        return
    for index in range(6):
        x = 2.1 + 3.7 * index
        box(
            "Garden service handrail post",
            (x - 0.05, 10.7, -0.06),
            (x + 0.05, 10.82, 1.67),
            m["metal"],
            0.008,
        )
    box(
        "Garden service handrail",
        (1.4, 10.68, 1.52),
        (21.5, 10.82, 1.65),
        m["metal"],
        0.009,
    )
    for x, y in [(-1.9, 7.3), (6.8, 7.7), (19.7, 7.6), (22.1, 3.3)]:
        box(
            "Weathered retaining kerb",
            (x - 0.48, y - 0.87, -0.08),
            (x + 0.47, y + 0.82, 0.35),
            m["wood"],
            0.029,
        )


def yard(world: World, role: int, m: Mats, dressed: bool) -> Record:
    surroundings(m, dressed)
    for i, k in enumerate(("J", "K", "L", "R")):
        basin(k, 5 * i + 0.10, 0.10, 5 * i + 4.9, 5.40, m)
    basin("B", 0.13, 5.5, 4.89, 9.55, m)
    wall_x(0, 0, 9.55, (), m)
    wall_x(20, 0, 5.5, (), m)
    wall_y(9.55, -0.16, 5.16, (), m)
    wall_x(5, 5.5, 9.55, (), m)
    wall_y(5.5, 0, 5.01, [(2.06, 3.24, MAIN_CREST)], m)
    wall_y(5.5, 5.00, 20.1, (), m)
    wall_x(
        5,
        0,
        5.5,
        [(0.91, 2.13, MAIN_CREST), (3.49, 4.66, world.west / 100)],
        m,
        hidden=1 if role == 3 else None,
    )
    wall_x(10, 0, 5.5, [(2.03, 3.29, MAIN_CREST)], m)
    wall_x(15, 0, 5.5, [(2.03, 3.29, MAIN_CREST)], m)
    mouths = [
        (x - 0.63, x + 0.63, world.east / 100 if k == "L" else MAIN_CREST)
        for k, x in PORT_X.items()
    ]
    wall_y(0, 0, 20.1, mouths, m, hidden=1 if role == 2 else None)
    for label, xy, grips in [
        ("A", (1.78, 5.49), [(2.06, 5.5), (3.24, 5.5)]),
        ("B", (5.01, 0.61), [(5, 0.91), (5, 2.13)]),
        ("C", (10.01, 3.58), [(10, 2.03), (10, 3.29)]),
        ("D", (15.01, 3.58), [(15, 2.03), (15, 3.29)]),
    ]:
        entrance(label, xy, grips, m)
    for x, y, name in [
        (2.25, 2.74, "J"),
        (7.54, 3.58, "K"),
        (12.52, 3.58, "L"),
        (17.67, 3.61, "TEST FLOOR"),
        (2.66, 7.79, "BLUE BAY"),
    ]:
        plate(name, (x, y, 0.161), m, size=0.38)
    for k, x in PORT_X.items():
        for side in (-1, 1):
            x1 = x + side * 0.68
            box(
                "Registered cast gallery-mouth trim",
                (x1 - 0.093, -0.19, 0.10),
                (x1 + 0.09, 0.196, 1.26),
                m[k],
                0.014,
            )
        plate(k, (x + 0.93, 0.0, RIM + 0.015), m, tint=k, size=0.34)
    matches = {}
    matches["a"] = staff(3.56, 5.28, MAIN_CREST, m, (3.24, 5.333))
    matches["b"] = staff(4.24, 2.21, MAIN_CREST, m, (4.84, 2.13))
    matches["west"] = staff(
        4.24, 4.72, world.west / 100, m, (4.84, 4.66), hidden=role == 3
    )
    matches["c"] = staff(9.23, 3.39, MAIN_CREST, m, (9.84, 3.29))
    matches["d"] = staff(14.23, 3.39, MAIN_CREST, m, (14.84, 3.29))
    matches["east"] = staff(
        13.36, -0.188, world.east / 100, m, (13.13, -0.14), hidden=role == 2
    )
    gallery_port_hardware(world, m, open_cover=False)
    return {
        "staffs": {
            k: matches[k]
            for k in (("a", "b", "west") if role == 2 else ("c", "d", "east"))
        },
        "candidate_centers": {
            "A": [1.78, 5.49, 1.33],
            "B": [5.01, 0.61, 1.33],
            "C": [10.01, 3.58, 1.33],
            "D": [15.01, 3.58, 1.33],
        },
        "ports": {k: [x + 0.93, 0.0, RIM + 0.048] for k, x in PORT_X.items()},
        "rim_cm": RIM_CM,
        "floor_height_cm": [12, 14.8],
        "actual_leak_free_dividers": True,
    }


def gallery_port_hardware(world: World, m: Mats, open_cover: bool) -> Record:
    floor = 0.239
    lo, hi = sorted([12.5, PORT_X[world.seat]])
    plugs = [k for k in ("K", "R") if k != world.seat]
    spare = PORT_X[plugs[0]]
    for k, x in PORT_X.items():
        box(
            "Permanent lintel spanning the recessed inner sill",
            (x - 0.73, -0.199, 1.239),
            (x + 0.73, 0.236, 1.38),
            m["cap"],
            0.008,
        )
        box(
            "Fixed outlet conduit bed inside wall",
            (x - 0.55, -2.08, 0.045),
            (x + 0.55, -0.16, floor),
            m["trough"],
            0,
        )
        for side in (-1, 1):
            pos = x + side * 0.605
            box(
                "Fixed sealed neck wall",
                (pos - 0.070, -2.16, 0.04),
                (pos + 0.070, 0.102, RIM),
                m["metal"],
                0.008,
            )
        box(
            "Rigid enamel witness on single through-wall conduit",
            (x - 0.73, -1.48, 1.215),
            (x + 0.73, -1.04, 1.295),
            m[k],
            0.014,
        )
        if open_cover:
            plate(k, (x, -1.29, 1.295), m, reverse=True, tint=k, size=0.37)
    outline = [
        (lo - 0.55, -4.66),
        (hi + 0.55, -4.66),
        (hi + 0.55, -2.08),
        (hi - 0.55, -2.08),
        (hi - 0.55, -3.56),
        (lo + 0.55, -3.56),
        (lo + 0.55, -2.08),
        (lo - 0.55, -2.08),
    ]
    corners = [(x, y, z) for z in (0.044, floor) for x, y in outline]
    n = len(outline)
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    trough = mesh("Single continuous cast U floor", corners, faces, m["trough"])
    sheltered(trough, not open_cover)
    if len(trough.data.vertices) != 16:
        raise ValueError("A gallery path was not formed as one cast floor.")
    runs = [
        (lo - 0.67, -4.78, hi + 0.67, -4.66),
        (lo + 0.55, -3.59, hi - 0.55, -3.47),
        (lo - 0.67, -4.74, lo - 0.55, -1.99),
        (hi + 0.55, -4.74, hi + 0.67, -1.99),
        (lo + 0.55, -3.56, lo + 0.67, -1.99),
        (hi - 0.67, -3.56, hi - 0.55, -1.99),
    ]
    for x, y, X, Y in runs:
        part = box(
            "Continuous impermeable U-cassette side",
            (x, y, 0.03),
            (X, Y, 1.24),
            m["metal"],
            0.006,
        )
        sheltered(part, not open_cover)
    stop = box(
        "A real full-depth blanking panel in the spare end",
        (spare - 0.683, -2.43, 0.039),
        (spare + 0.683, -2.035, 1.278),
        m["brass"],
        0.014,
    )
    sheltered(stop, not open_cover)
    for dx in (-0.43, 0.43):
        bracket = box(
            "Visible top tab on the fully seated blind plug",
            (spare + dx - 0.10, -2.34, 1.276),
            (spare + dx + 0.10, -2.108, 1.328),
            m["seal"],
            0.02,
        )
        sheltered(bracket, not open_cover)
    if not open_cover:
        # The inside lip is upstream of the opaque service roof, and the
        # interchangeable portions are entirely below the broad cover.
        box(
            "Opaque stone cover over the entire spare gallery",
            (6.3, -4.90, 1.232),
            (18.7, -1.12, 1.38),
            m["stone"],
            0.008,
        )
        for i in range(6):
            left = 6.67 + 2.04 * i
            box(
                "Stone gallery lid surface block",
                (left, -4.85, 1.373),
                (left + 1.99, -1.13, 1.406),
                m["cap"],
                0.014,
            )
    return {
        "chosen": world.seat,
        "unused": plugs[0],
        "ports": {k: [x, -1.29, 1.33] for k, x in PORT_X.items()},
        "cross_point": [12.5, -4.16, 0.24],
        "loop_centers": [[x, -4.16, 0.24] for x in (7.5, 12.5, 17.5)],
        "seat_centers": [[x, -2.28, 1.28] for x in (7.5, 12.5, 17.5)],
        "continuous_cassette_bottom_width_m": 1.1,
        "seal_top_cm": 127.8,
        "seal_bottom_cm": 3.9,
    }


def gallery(world: World, m: Mats, dressed: bool) -> Record:
    ground(m, (5.2, -7, 19.8, 1.3))
    wall_y(
        0,
        5.6,
        19.4,
        [
            (x - 0.63, x + 0.63, world.east / 100 if k == "L" else MAIN_CREST)
            for k, x in PORT_X.items()
        ],
        m,
        hidden=1,
    )
    for x in (5.62, 19.3):
        box(
            "Exterior garage lintel piers",
            (x - 0.12, -5.05, -0.065),
            (x + 0.12, -0.25, 1.22),
            m["stone"],
            0.009,
        )
    result = gallery_port_hardware(world, m, open_cover=True)
    if dressed:
        for x in (6.1, 18.95):
            box(
                "Idle handled masonry plank",
                (x - 0.14, -5.30, -0.053),
                (x + 0.14, -4.42, 0.12),
                m["wood"],
                0.023,
            )
    return result
