"""A two-axis cargo case crosses a stepped archive floor."""

from collections import deque

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    paint,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("wide", "rise", "neck", "wheel")
STAIR_EDGE = ("T", "B")
LANDING_HEIGHT = 0.52
BASE_WORLD = dict(wide=1, rise=1, neck=1, wheel=0)
TWIN_WORLD = {**BASE_WORLD, "rise": 0}
CONTROLS = {
    "second_turntable": ({**BASE_WORLD, "wheel": 1}, "ACD"),
    "level_landing": (TWIN_WORLD, "ABC"),
    "wide_door": ({**BASE_WORLD, "neck": 0}, "ACD"),
    "narrow_branch": ({**BASE_WORLD, "wide": 0}, "A"),
}
NODES = {
    "S": (-9.0, -6.0),
    "P": (-3.0, -6.0),
    "U": (3.0, -6.0),
    "V": (9.0, -6.0),
    "A": (3.0, -12.0),
    "T": (-3.0, 0.0),
    "W": (3.0, 0.0),
    "D": (9.0, 0.0),
    "B": (-3.0, 6.0),
    "G": (3.0, 6.0),
    "C": (9.0, 6.0),
}
EDGES = (
    ("S", "P"),
    ("P", "U"),
    ("U", "V"),
    ("U", "A"),
    ("P", "T"),
    ("T", "W"),
    ("T", "B"),
    ("W", "G"),
    ("G", "C"),
    ("V", "D"),
)


def answer(w: dict[str, int]) -> str:
    pending = deque([("S", 0)])
    visited = set()
    wide = {("T", "W"), ("U", "A")}
    if w["wide"]:
        wide.add(("P", "T"))
    if not w["neck"]:
        wide.add(("V", "D"))
    wheels = {"T", "G"} | ({"V"} if w["wheel"] else set())
    while pending:
        here, axis = pending.popleft()
        if (here, axis) in visited:
            continue
        visited.add((here, axis))
        if here in wheels:
            pending.append((here, 1 - axis))
        for a, b in EDGES:
            if here not in (a, b) or (w["rise"] and (a, b) == STAIR_EDGE):
                continue
            needs_axis = int(NODES[a][0] == NODES[b][0])
            if needs_axis == axis or (a, b) in wide:
                pending.append((b if here == a else a, axis))
    return "".join(label for label in "ABCD" if any(n == label for n, _ in visited))


def draw(w: dict[str, int]) -> Space:
    s = Space()
    raised = LANDING_HEIGHT * w["rise"]
    s.floor((0.0, -2.5), (25.0, 24.0), -0.58, (127, 133, 125))
    for label, (x, y) in NODES.items():
        z = raised if label == STAIR_EDGE[1] else 0.0
        s.floor((x, y), (4.1, 4.1), z, STONE)
        if label in "ABCD":
            s.box((x, y, z + 0.025), (1.55, 1.1, 0.05), PALETTE["ABCD".index(label)])
            s.label(label, (x, y, z + 0.057), 0.57, color=(242, 240, 220))
        if label in ("T", "G") or (label == "V" and w["wheel"]):
            s.cylinder((x, y, 0.055), 1.72, 0.10, BASE, "Round flush turntable")
            s.cylinder((x, y, 0.12), 0.37, 0.032, PALETTE[1], "Locking turn handle")
        elif label == "V":
            s.box((x, y, 0.05), (3.15, 3.15, 0.1), PALETTE[5], "Fixed square hatch")
            for i in (-1, 1):
                for j in (-1, 1):
                    s.cylinder(
                        (x + i * 1.3, y + j * 1.3, 0.12),
                        0.08,
                        0.04,
                        STONE,
                        "Hatch fastener",
                    )

    for a, b in EDGES:
        x, y = NODES[a]
        xx, yy = NODES[b]
        cx, cy = (x + xx) / 2, (y + yy) / 2
        wide = (a, b) in {("T", "W"), ("U", "A")}
        wide |= (a, b) == ("P", "T") and bool(w["wide"])
        wide |= (a, b) == ("V", "D") and not w["neck"]
        width = 3.74 if wide else 1.63
        floor_z = raised if (a, b) == STAIR_EDGE else 0.0
        north = x == xx
        if (a, b) == STAIR_EDGE and raised:
            s.floor((cx, cy + 0.32), (width, 1.31), floor_z, (188, 180, 158))
            for index in range(3):
                ty = cy - 0.86 + 0.225 * index
                tz = LANDING_HEIGHT * (index + 1) / 4
                s.floor(
                    (cx, ty), (width, 0.24), tz, (183 - 7 * index, 173 - 6 * index, 147)
                )
                s.box(
                    (cx, ty - 0.097, tz - 0.022),
                    (width - 0.06, 0.041, 0.075),
                    PALETTE[1],
                    "Exposed stair nosing",
                )
        else:
            s.floor(
                (cx, cy),
                (width, 2.03) if north else (2.03, width),
                floor_z,
                (188, 180, 158),
            )
        for sign in (-1, 1):
            bx, by = (
                (cx + sign * width / 2, cy) if north else (cx, cy + sign * width / 2)
            )
            s.box(
                (bx, by, floor_z + 0.22),
                (0.18, 0.76, 0.44) if north else (0.76, 0.18, 0.44),
                BASE,
                "Jamb",
            )
            if (a, b) in (("P", "T"), ("V", "D")):
                name = f"{a}{b}{sign}"
                s.mark(name, (bx, by, floor_z + 0.46), PALETTE[6], 0.14)

    s.mark("step", (-3.0, 2.96, raised + 0.05), PALETTE[3], 0.11)
    s.box((-4.28, 2.96, -0.27), (0.28, 0.28, 0.60), BASE, "Level reference head")
    s.mark("level", (-4.28, 2.96, 0.05), PALETTE[3], 0.11)
    s.mark("wheel", (9.0, -6.0, 0.15), PALETTE[1 if w["wheel"] else 5], 0.23)
    for x, y in ((0.0, -6.0), (5.1, -6.0)):
        s.cylinder((x, y, 0.023), 0.18, 0.04, PALETTE[0], "Alignment inset")
        s.box(
            (x + 0.35, y, 0.03),
            (0.15, 0.15, 0.06),
            PALETTE[0],
            "Square alignment inset",
        )

    for k in range(6):
        s.box(
            (-10.18 + 0.43 * k, -6.0, 0.055),
            (0.16, 1.72, 0.11),
            PALETTE[6],
            "Striped cargo mat",
        )
    s.box((-9.0, -6.0, 0.31), (3.0, 1.0, 0.46), PALETTE[0], "Long glazed crate")
    s.box((-9.0, -6.0, 0.59), (2.88, 0.82, 0.08), (102, 157, 165), "Glazing")
    s.box((-9.0, -6.0, 0.67), (0.24, 0.24, 0.12), STONE, "Single square deck key")
    for x, y in (
        (-11.2, -7.4),
        (-10.8, -4.6),
        (4.3, 7.5),
        (-4.4, 7.5),
        (10.6, 1.4),
        (2.2, -13.5),
    ):
        s.clutter((x, y, 0.26 + (raised if (x, y) == (-4.4, 7.5) else 0.0)))
    s.floor((-11.0, 5.0), (3.5, 3.3), 0.0, TIMBER)
    s.box(
        (-11.0, 5.0, 0.4), (1.85, 0.82, 0.65), PALETTE[3], "Spare maintenance trolley"
    )
    for y in (4.8, 5.2):
        s.cylinder((-11.0, y, 0.78), 0.095, 0.15, STONE, "Two-pin trolley key")

    s.shot((-9.0, -8.6, 8.0), (-9.0, -6.0, 0.0), 6.2)
    s.shot((0.0, 8.8, 18.0), (0.0, -8.1, 0.1), 19.9, "PT-1", "PT1")
    s.shot((7.15, 1.6, 25.0), (7.15, 1.65, 0.1), 18.2, "VD-1", "VD1")
    s.shot((5.0, -8.2, 26.0), (5.0, -4.2, 0.0), 12.8, "wheel")
    s.shot((-11.0, 2.1, 6.1), (-11.0, 5.0, 0.3), 4.8)
    s.shot((-3.0, -4.0, 4.75), (-3.0, 3.35, 0.25), 9.4, "step", "level")
    return s


def decode(e: Record) -> dict[str, int]:
    one = e["2"]
    two = e["3"]
    threshold = e["6"]
    difference = point(threshold, "level")[1] - point(threshold, "step")[1]
    return {
        "wide": int(abs(point(one, "PT-1")[0] - point(one, "PT1")[0]) > 145),
        "rise": int(difference > 10),
        "neck": int(abs(point(two, "VD-1")[0] - point(two, "VD1")[0]) < 160),
        "wheel": int(paint(e["4"], "wheel") == 1),
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
