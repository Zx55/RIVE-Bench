"""Ball runs join only through adjacent continuous sections at compatible heights."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = (
    *(f"{route}{field}" for route in "ABCD" for field in ("join", "fall", "out")),
    "Croute",
)
BASE_WORLD = dict(zip(FIELDS, (0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0), strict=True))
TWIN_WORLD = BASE_WORLD | {"Croute": 1}
CONTROLS = {
    "follow_straight_plan": (TWIN_WORLD, "CD"),
    "joined_first_run": (BASE_WORLD | {"Ajoin": 1}, "AD"),
    "downhill_b": (BASE_WORLD | {"Bfall": 1}, "BD"),
    "tray_stopped": (BASE_WORLD | {"Dout": 0}, ""),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        route
        for route in "ABCD"
        if all(w[f"{route}{field}"] for field in ("join", "fall", "out"))
        and (route != "C" or w["Croute"] == 1)
    )


def rail(
    s: Space,
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    bed: tuple[int, int, int] = (151, 110, 65),
) -> None:
    s.beam(a, b, 0.23, bed, "Continuous rail bed")
    for offset in (-0.12, 0.12):
        s.beam(
            (a[0], a[1] + offset, a[2] + 0.10),
            (b[0], b[1] + offset, b[2] + 0.10),
            0.065,
            BASE,
            "Rail guard",
        )
    x = (a[0] + b[0]) / 2
    y = (a[1] + b[1]) / 2
    z = (a[2] + b[2]) / 2
    s.beam((x, y, 0.0), (x, y, z - 0.08), 0.14, TIMBER, "Rail stand")


def branch(
    s: Space,
    incoming: tuple[float, float, float],
    red_end: tuple[float, float, float],
    red_installed: bool,
) -> None:
    x, y, z = 5.0, incoming[1], 3.23
    rail(s, incoming, (x, y, z))
    for key, red, color in (("red", True, PALETTE[3]), ("blue", False, PALETTE[0])):
        lip = z if red == red_installed else 2.55
        shoulder = (x + 0.5, y, lip - 0.11)
        rail(s, (x, y, lip), shoulder, color)
        if red:
            rail(s, shoulder, red_end, color)
        else:
            elbow = (6.42, 2.82, 1.42)
            rail(s, shoulder, elbow, color)
            rail(s, elbow, (7.33, 2.82, 0.58), color)
        s.mark(f"C{key}", (x + 0.20, y - 0.16, lip + 0.04), color, 0.105, face="front")

    s.mark("Cfeed", (x - 0.24, y - 0.16, z + 0.04), PALETTE[2], 0.105, face="front")
    s.box((7.35, 2.82, 0.24), (1.07, 1.06, 0.48), PALETTE[0], "Separate blue box")
    s.box((7.81, 2.82, 0.50), (0.13, 1.04, 0.36), PALETTE[0], "Blue catch back wall")
    s.mark("blueend", (7.33, 2.82, 0.76), PALETTE[6], 0.13)


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (22.0, 16.0), 0.0, (130, 142, 136))
    for i, route in enumerate("ABCD"):
        y = -4.8 + 3.2 * i
        q = -6.0 + i * 4.0
        color = PALETTE[i]
        start = (-8.15, y, 5.9 - 0.16 * i)
        approach = (q - 1.05, y, 4.45)
        outlet = (q + 1.05, y, 3.85 if w[f"{route}fall"] else 5.55)
        if not w[f"{route}join"]:
            approach = (approach[0], y, 3.2 if route == "D" else 5.3)
        rail(s, start, approach)
        mid = (q, y, 4.31 if w[f"{route}join"] else 4.45)
        p = (q, y, mid[2] if w[f"{route}join"] else approach[2] - 0.14)
        rail(s, approach, p)
        rail(s, mid, outlet)
        end = (8.65, y, 0.82) if w[f"{route}out"] else (7.0, y, 0.95)
        if route == "C":
            branch(s, outlet, end, w["Croute"] == 1)
        else:
            rail(s, outlet, end)
        s.box(
            (-8.28, y, start[2] - 0.08), (1.35, 0.96, 0.20), color, "Lettered inlet pad"
        )
        s.label(route, (-8.58, y, start[2] + 0.05), 0.54, color=PALETTE[6])
        s.mark(f"{route}in", (q - 0.23, y - 0.24, p[2] + 0.09), color, 0.15)
        s.mark(f"{route}join", (q + 0.23, y - 0.24, mid[2] + 0.09), color, 0.15)
        s.mark(f"{route}exit", (q + 1.27, y - 0.24, outlet[2] + 0.09), color, 0.15)
        s.mark(f"{route}end", (end[0], y, end[2] + 0.19), color, 0.14)
        s.clutter((-9.45, y - 0.68, 0.36), size=(1.1, 0.56, 0.72))
    s.box((9.0, 0.0, 0.21), (1.2, 11.2, 0.42), PALETTE[3], "Broad red catch tray")
    for x in (8.47, 9.53):
        s.box((x, 0.0, 0.5), (0.13, 11.12, 0.26), PALETTE[3], "Raised tray edge")
    s.box((9.0, 0.0, 0.62), (0.11, 11.12, 0.05), PALETTE[3], "Catch tray rim")
    s.box((6.25, -0.55, 3.38), (3.12, 0.19, 2.20), BASE, "Lane C access guard")
    for x in (4.79, 7.72):
        s.box((x, -0.55, 1.16), (0.14, 0.31, 2.32), BASE, "Access guard post")
    s.mark("rim", (8.5, 5.28, 0.59), PALETTE[3], 0.16)
    s.mark("outer", (9.5, 5.28, 0.59), PALETTE[3], 0.16)
    s.box((-4.8, 7.15, 0.22), (7.0, 0.7, 0.42), PALETTE[2], "Independent green tray")
    rail(s, (-9.0, 7.15, 2.4), (-4.7, 7.15, 0.4))
    for i in range(3):
        s.cylinder(
            (-8.9 + i * 0.45, 7.15, 0.34),
            0.10,
            0.05,
            PALETTE[6],
            "Green assembly fastener",
        )
    for x in (-5.0, -0.5, 4.0, 9.0):
        s.clutter((x, -6.65, 0.38), color=TIMBER, size=(0.8, 0.5, 0.76))
    s.shot((-1.73, -0.5, 30.0), (-1.73, -0.48, 2.0), 17.10)
    s.shot(
        (0.52, -28.0, 12.0),
        (0.52, 0.0, 3.6),
        15.10,
        *(f"{r}{field}" for r in "ABCD" for field in ("in", "join", "exit")),
    )
    s.shot(
        (8.10, 0.11, 25.0),
        (8.10, 0.15, 0.5),
        16.7,
        "rim",
        "outer",
        "blueend",
        *(f"{r}end" for r in "ABCD"),
    )
    s.shot(
        (5.15, 0.42, 3.25),
        (5.15, 1.65, 3.25),
        5.36,
        "Cfeed",
        "Cred",
        "Cblue",
    )
    s.shot((-6.8, 7.28, 11.0), (-6.8, 7.31, 0.7), 5.0)
    return s


def _branch_gaps(e: Record) -> tuple[float, float]:
    feed, red, blue = (point(e["4"], key)[1] for key in ("Cfeed", "Cred", "Cblue"))
    return abs(red - feed), abs(blue - feed)


def audit(e: Record) -> Record:
    red, blue = _branch_gaps(e)
    return {
        "pixel_uncertainty_each_center": 3,
        "incoming_to_red_gap_px": [max(0, red - 6), red + 6],
        "incoming_to_blue_gap_px": [max(0, blue - 6), blue + 6],
    }


def decode(e: Record) -> dict[str, int]:
    side, tray = e["2"], e["3"]
    left, right = (point(tray, key)[0] for key in ("rim", "outer"))
    values = {}
    for route in "ABCD":
        before, after, exit_y = (
            point(side, f"{route}{field}")[1] for field in ("in", "join", "exit")
        )
        location = point(tray, f"{route}end")[0]
        join_gap = abs(before - after)
        fall = exit_y - after
        edge_distance = min(abs(location - left), abs(location - right))
        if abs(join_gap - 22) <= 6 or abs(fall) <= 6 or edge_distance <= 6:
            raise ValueError(
                f"Unresolved join, grade or discharge of {route}: {(join_gap, fall, edge_distance)}"
            )
        values[f"{route}join"] = int(join_gap < 22)
        values[f"{route}fall"] = int(fall > 0)
        values[f"{route}out"] = int(left < location < right)
    red, blue = _branch_gaps(e)
    if min(red, blue) + 6 > 28 or max(red, blue) - 6 < 50:
        raise ValueError(f"Unresolved split-rail lip heights: {(red, blue)}")
    if point(tray, "blueend")[0] + 6 >= left:
        raise ValueError("The blue discharge may coincide with the red catch tray.")

    values["Croute"] = int(red < blue)
    return values


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
