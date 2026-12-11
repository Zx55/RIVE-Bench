"""Planar rooftop canopy, clips, gutters, and measured vertical corner shoes."""

from spatial_benchmark.dataset.authoring.service_scene import Space
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "roof_canopy_rolling_ball"
TITLE = "Rooftop canopy and runoff"
QUERY = "planar_roof_first_gutter"
QUESTION = (
    "A ball released from rest at the yellow cross rolls down the plane of the "
    "canopy. Which gutter does it reach first? Choose one."
)
OPTIONS = {letter: f"Gutter {letter}" for letter in "ABCD"}
SOURCE = (1, 2)
RELEASE = (1, 2, 3)
CORNERS = {"sw": (0, 0), "se": (8, 0), "ne": (8, 6), "nw": (0, 6)}
COLORS = ((245, 94, 93), (64, 200, 166), (113, 152, 255), (225, 161, 235))
REFERENCE = (244, 185, 61)
RIM = (91, 108, 112)
WORLDS = {"base": [220, 60], "twin": [50, 210]}
FIELDS = (
    "riseX",
    "riseY",
    "nearWest",
    "farWest",
    "nearNorth",
    "farNorth",
    "nearEast",
    "farEast",
    "nearSouth",
    "farSouth",
)
EXACT_XY = (4000, 3000, 8000, 6000)


def readings(
    gx: int, gy: int, x: int, y: int, east: int, north: int
) -> tuple[int, ...]:
    east_edge = east - x
    north_edge = north - y
    return (
        gx,
        gy,
        y * gx - x * gy,
        north_edge * gx + x * gy,
        -x * gy - north_edge * gx,
        -east_edge * gy + north_edge * gx,
        -y * gx - east_edge * gy,
        -north_edge * gx + east_edge * gy,
        x * gy - y * gx,
        east_edge * gy + y * gx,
    )


def slope(w: list[int], x: float, y: float) -> float:
    return 2.72 + (w[0] * x + w[1] * y) / 1000


def roof(w: list[int]) -> Space:
    s = Space(lighting=(0.48, 300))
    s.floor((4, 3), (13.6, 11.8), color=(179, 175, 146))
    for k in range(-2, 12):
        s.box(
            (float(k), 3, 0.002),
            (0.017, 11.7, 0.002),
            (141, 139, 116),
            "Roof tile seam",
        )
    for k in range(-2, 9):
        s.box(
            (4, float(k), 0.004),
            (13.5, 0.017, 0.002),
            (141, 139, 116),
            "Roof tile seam",
        )
    s.box((4, 3, -0.36), (13.6, 11.8, 0.41), (151, 123, 111), "Rooftop block")
    for p in [(4, 8.65, 0.32), (4, -2.73, 0.32)]:
        s.box(p, (13.6, 0.25, 0.62), (165, 143, 127), "Painted terrace lip")
    for dx in (-2.65, 10.65):
        s.box((dx, 3, 0.32), (0.25, 11.3, 0.62), (165, 143, 127), "Roof parapet")
    s.box(
        (10.05, 5.98, 1.18), (1.1, 2.8, 2.36), (154, 151, 129), "Roof access bulkhead"
    )
    s.box((9.46, 5.98, 1.03), (0.046, 1.31, 2.01), (85, 108, 114), "Hatch door")
    s.clutter((7.9, 7.72, 0.35), (170, 176, 177), (0.69, 0.48, 0.70))
    s.clutter((1.9, -1.5, 0.30), (147, 119, 84), (0.89, 0.56, 0.60))
    s.clutter((-1.38, 6.35, 0.25), (116, 139, 113), (1.20, 0.45, 0.50))
    for p in [(9.15, -0.4, 0.28), (0.45, 7.52, 0.24), (-1.02, 0.97, 0.20)]:
        s.cylinder(p, 0.21, 2 * p[2], (132, 148, 143), "Rooftop planter")
    topkeys = []
    survey = []
    for (key, (x, y)), color in zip(CORNERS.items(), COLORS, strict=True):
        z = slope(w, x, y)
        s.box((x, y, z / 2), (0.15, 0.17, z), RIM, "Canopy stanchion")
        s.box((x, y, 0.48), (0.37, 0.30, 0.94), (91, 98, 91), "Clipped shoe")
        s.box((x, y, z - 0.75), (0.30, 0.26, 0.31), RIM, "Rail connector")
        s.mark(key + "plan", (x, y, z + 0.08), color, 0.09)
        s.mark(key + "foot", (x, y - 0.155, 0.82), color, 0.074, face="front")
        s.mark(key + "high", (x, y - 0.138, z - 0.77), color, 0.074, face="front")
        topkeys.append(key + "plan")
        if key != "nw":
            survey.extend((key + "foot", key + "high"))
    for letter, (corner1, corner2) in zip(
        OPTIONS, (("sw", "nw"), ("nw", "ne"), ("ne", "se"), ("se", "sw")), strict=True
    ):
        x, y = CORNERS[corner1]
        u, v = CORNERS[corner2]
        s.beam(
            (x, y, slope(w, x, y) - 0.027),
            (u, v, slope(w, u, v) - 0.027),
            0.13,
            RIM,
            "Drain gutter",
        )
        point_x, point_y = (x + u) / 2, (y + v) / 2
        dx = 0.26 if letter == "C" else -0.26 if letter == "A" else 0
        dy = 0.26 if letter == "B" else -0.26 if letter == "D" else 0
        s.box(
            (point_x + dx, point_y + dy, slope(w, point_x, point_y) + 0.11),
            (0.33, 0.25, 0.045),
            (207, 198, 170),
            "Gutter tag",
        )
        s.label(
            letter,
            (point_x + dx, point_y + dy, slope(w, point_x, point_y) + 0.137),
            0.22,
        )
    start = (4, 3)
    s.mark("start", (*start, slope(w, *start) + 0.045), REFERENCE, 0.10)
    for x, y in ((3.80, 3.0), (4.20, 3.0), (4.0, 2.80), (4.0, 3.20)):
        s.box(
            (x, y, slope(w, x, y) + 0.041),
            (0.12, 0.10, 0.018),
            (237, 186, 64),
            "Inset cross in paint",
        )
    for k, (x, y) in {"origin": (1, 1), "oneX": (2, 1), "oneY": (1, 2)}.items():
        s.mark(k, (x, y, slope(w, x, y) + 0.06), REFERENCE, 0.051)
        topkeys.append(k)
    s.box((1.3, -0.5, 1.16), (0.12, 0.15, 2.32), RIM, "Carded one-metre standard")
    for k, z in (("zLow", 0.80), ("zHigh", 1.80)):
        s.mark(k, (1.3, -0.59, z), REFERENCE, 0.07, face="front")
        survey.append(k)
    s.label("1 m", (1.50, -0.62, 1.30), 0.13, face="front")
    # The rim below the canopy is the same level reference throughout.
    for u, v in (("sw", "se"), ("nw", "ne"), ("sw", "nw"), ("se", "ne")):
        p, q = CORNERS[u], CORNERS[v]
        s.beam((*p, 0.68), (*q, 0.68), 0.092, RIM, "Level base rim")
    corners = [(*p, slope(w, *p)) for p in CORNERS.values()]
    s.solids.append(
        {"kind": "canopy_sheet", "color": (127, 136, 124), "corners": corners}
    )
    s.shot((4, 3, 22), (4, 3, 0), 10.2, *topkeys, "start", height_pixels=850)
    s.shot((14.8, -19.6, 2.72), (4, 2.9, 2.17), 12.1, *survey)
    s.shot((8.4, 3.95, 1.62), (10.05, 5.98, 1.03), 2.65)
    return s


def layout() -> Record:
    worlds = {}
    for variant, angles in WORLDS.items():
        values = readings(*angles, *EXACT_XY)
        key = "A" if values[2] > 0 else "D"
        worlds[variant] = {
            "witness": dict(zip(FIELDS, values, strict=True)),
            "answer": key,
            **roof(angles).record(),
        }
    return {"names": list(FIELDS), "worlds": worlds}
