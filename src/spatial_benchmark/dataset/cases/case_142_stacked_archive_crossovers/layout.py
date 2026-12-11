"""Directed paths through two independently registered stacked stair landings."""

from collections import deque

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point

CASE_ID = "stacked_archive_crossovers"
QUERY = CASE_ID
TITLE = "Stacked archive crossovers"
QUESTION = (
    "Follow the arrows and stay on joined walkways. "
    "Which bays can you reach from both S and T? Select all that apply."
)
OPTIONS = {key: f"Bay {key}" for key in "ABCD"}
FIELDS = ("south", "north", "upper", "lower", "southbound", "eastbound")
PUBLIC = dict.fromkeys(FIELDS, 1) | {"upper": 0, "lower": 0}
TWIN = PUBLIC | {"upper": 1}
CONTROLS = {
    "other_upper_landing": (TWIN, "ABC"),
    "other_lower_landing": (PUBLIC | {"lower": 1}, "CD"),
    "both_other_landings": (TWIN | {"lower": 1}, "ACD"),
    "flattened_landings": (PUBLIC | {"upper": 2, "lower": 2}, "ABCD"),
    "allow_reverse": (PUBLIC | {"southbound": 2, "eastbound": 2}, "BCD"),
    "reverse_south_entry": (PUBLIC | {"south": 0}, "A"),
    "reverse_north_entry": (PUBLIC | {"north": 0}, "B"),
}
LOCAL = ("SA", "HC", "TB", "KD")

S = (-7.4, -5.5, 1.34)
H = (-2.0, -5.5, 0.48)
T = (7.8, 5.2, 1.88)
K = (-2.0, 5.2, 1.88)
A = (-8.9, -9.0, 1.34)
C = (-2.0, -9.0, 0.48)
B = (5.4, 0.0, 0.40)
D = (5.4, 0.0, 1.25)
TOP = (-2.0, -2.25, 1.88)
LEFT = (2.48, 0.0, 0.86)
ARCHIVE_GRAY = (164, 163, 148)
BRIDGE_BLUE = (115, 144, 157)
BRIDGE_SAND = (171, 150, 103)
DARK = (42, 51, 48)


def reached(edges: list[str], start: str) -> set[str]:
    queue = deque(start)
    known: set[str] = set()
    while queue:
        a = queue.popleft()
        if a not in known:
            known.add(a)
            queue.extend(y for x, y in edges if a == x)
    return known


def answer(w: dict[str, int]) -> str:
    edges = [
        *LOCAL,
        "SH" if w["south"] else "HS",
        "TK" if w["north"] else "KT",
    ]
    for mode, sense, choices in (
        ("upper", "southbound", ("KH", "KS")),
        ("lower", "eastbound", ("HB", "HD")),
    ):
        for path in choices if w[mode] == 2 else (choices[w[mode]],):
            if w[sense] != 0:
                edges.append(path)
            if w[sense] != 1:
                edges.append(path[::-1])
    both = reached(edges, "S") & reached(edges, "T")
    return "".join(label for label in OPTIONS if label in both)


def arrow(s: Space, a: Point, b: Point, *, color: tuple[int, int, int] = DARK) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx * dx + dy * dy) ** 0.5
    x, y = dx / length, dy / length
    s.beam(a, b, 0.063, color, "Painted one-way shaft")
    for side in (-1, 1):
        foot = (
            b[0] - 0.29 * x + side * 0.18 * y,
            b[1] - 0.29 * y - side * 0.18 * x,
            b[2],
        )
        s.beam(foot, b, 0.063, color, "Painted one-way arrowhead")


def deck(
    s: Space,
    a: Point,
    b: Point,
    color: tuple[int, int, int],
    *,
    width: float = 1.30,
    stairs: bool = False,
) -> None:
    dx, dy, dz = (v - u for u, v in zip(a, b, strict=True))
    length = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / length, dy / length
    if stairs:
        n = max(5, round(length / 0.34))
        for side in (-1, 1):
            off = side * width * 0.36
            s.beam(
                (a[0] - off * uy, a[1] + off * ux, a[2] - 0.21),
                (b[0] - off * uy, b[1] + off * ux, b[2] - 0.21),
                0.23,
                BASE,
                "Long steel stair stringer",
            )
        for i in range(n):
            mid = (i + 0.5) / n
            z = a[2] + dz * mid
            s.box(
                (a[0] + dx * mid, a[1] + dy * mid, z - 0.074),
                (length / n + 0.006, width, 0.148)
                if abs(dx) > abs(dy)
                else (width, length / n + 0.006, 0.148),
                color,
                "Grip tread with short riser",
            )
    else:
        pitch = width / 9
        for i in range(9):
            offset = (i - 4) * pitch
            s.beam(
                (a[0] - offset * uy, a[1] + offset * ux, a[2] - pitch / 2),
                (b[0] - offset * uy, b[1] + offset * ux, b[2] - pitch / 2),
                pitch + 0.004,
                color,
                "Continuous walkway plank",
            )


def walkway(
    s: Space, nodes: list[Point], color: tuple[int, int, int] = ARCHIVE_GRAY
) -> None:
    for start, end in zip(nodes, nodes[1:]):
        deck(s, start, end, color)
    for x, y, z in nodes[1:-1]:
        s.floor((x, y), (1.30, 1.30), z + 0.019, color)
    for a, b in zip(nodes, nodes[1:]):
        d = (
            (a[0] * 0.38 + b[0] * 0.62),
            (a[1] * 0.38 + b[1] * 0.62),
            a[2] * 0.38 + b[2] * 0.62 + 0.033,
        )
        c = (
            (a[0] * 0.56 + b[0] * 0.44),
            (a[1] * 0.56 + b[1] * 0.44),
            a[2] * 0.56 + b[2] * 0.44 + 0.033,
        )
        if (d[0] - c[0]) ** 2 + (d[1] - c[1]) ** 2 > 0.13:
            arrow(s, c, d)


def landing(s: Space, at: Point, label: str, color: tuple[int, int, int]) -> None:
    x, y, z = at
    s.floor((x, y), (1.46, 1.55), z + 0.027, color)
    s.box((x, y, z + 0.012), (0.75, 0.59, 0.066), DARK, "Lettered landing plaque")
    s.label(label, (x, y, z + 0.055), 0.40, color=PALETTE[6])


def support(s: Space, x: float, y: float, height: float) -> None:
    s.box(
        (x, y, (height - 0.12) / 2 - 0.28),
        (0.18, 0.19, height - 0.12),
        BASE,
        "Standing steel frame leg",
    )
    s.box((x, y, -0.33), (0.38, 0.37, 0.13), TIMBER, "Steel post shoe")


def drawing(w: dict[str, int]) -> Space:
    s = Space()
    walkway(s, [S, (-8.9, -5.5, 1.34), A])
    walkway(
        s,
        [S, (-7.4, -6.84, 1.34), (-2.0, -6.84, 0.48), H]
        if w["south"]
        else [H, (-2.0, -6.84, 0.48), (-7.4, -6.84, 1.34), S],
    )
    walkway(s, [H, C])
    walkway(s, [T, K] if w["north"] else [K, T])
    walkway(s, [T, (7.8, 0, 0.40), B])
    walkway(s, [K, (-0.65, 3.61, 1.88), (5.4, 3.61, 1.25), D])

    s.floor((-1.63, 4.60), (1.48, 1.35), 1.902, BRIDGE_BLUE)
    s.box(
        (0.10, -4.05, 1.15),
        (0.23, 4.0, 2.80),
        BASE,
        "Rear workshop divider behind stair inspection",
    )
    upper_destination = H if w["upper"] == 0 else (-2.0, -5.5, 1.34)
    lower_destination = B if w["lower"] == 0 else D
    # Dedicated north aisle and the upper receiving shelf from the south entry.
    deck(s, S, (-2.0, -5.5, 1.34), BRIDGE_BLUE)
    deck(s, K, TOP, BRIDGE_BLUE)
    back_edge = (-2.0, -4.72, upper_destination[2])
    deck(s, TOP, back_edge, BRIDGE_BLUE, stairs=True)
    deck(s, back_edge, upper_destination, BRIDGE_BLUE)
    s.floor((-2.0, -5.48), (1.39, 1.56), 1.366, BRIDGE_BLUE)
    s.label("S", (-2.04, -5.85, 1.40), 0.32, color=DARK)
    s.floor((-2.0, -6.93), (1.40, 1.36), 0.506, BRIDGE_SAND)
    s.box(
        (-2.0, -6.93, 0.508),
        (0.57, 0.37, 0.034),
        DARK,
        "Visible H corridor identification",
    )
    s.label("H", (-2.03, -6.93, 0.530), 0.30, color=PALETTE[6])

    upper_arrow = [(-2.0, 1.78, 1.918), (-2.0, 0.78, 1.918)]
    arrow(s, *upper_arrow if w["southbound"] else upper_arrow[::-1])
    walkway(s, [H, (-3.62, -5.5, 0.48), (-3.62, 0, 0.86)], BRIDGE_SAND)
    deck(s, (-3.62, 0, 0.86), LEFT, BRIDGE_SAND)
    foot = (4.635, 0, lower_destination[2])
    deck(s, LEFT, foot, BRIDGE_SAND, stairs=True)
    deck(s, foot, lower_destination, BRIDGE_SAND)
    lower_arrow = [(-0.69, 0, 0.898), (0.51, 0, 0.898)]
    arrow(s, *lower_arrow if w["eastbound"] else lower_arrow[::-1])

    for p, label, tint in (
        (S, "S", BRIDGE_BLUE),
        (H, "H", BRIDGE_SAND),
        (T, "T", BRIDGE_BLUE),
        (K, "K", BRIDGE_BLUE),
        (A, "A", PALETTE[7]),
        (B, "B", BRIDGE_SAND),
        (C, "C", PALETTE[7]),
        (D, "D", BRIDGE_BLUE),
    ):
        landing(s, p, label, tint)
    s.floor((6.25, -0.46), (1.00, 0.62), 0.428, BRIDGE_SAND)
    s.box(
        (6.38, -0.55, 0.429),
        (0.51, 0.36, 0.034),
        DARK,
        "Visible B corridor identification",
    )
    s.label("B", (6.38, -0.55, 0.455), 0.28, color=PALETTE[6])
    s.label("D", (5.33, 0.55, 1.284), 0.28, color=DARK)

    # Survey fixings mark the entry and exit ends of the four actual arrows.
    sh = [
        (-6.20, -6.53, 1.34 + (0.48 - 1.34) * 1.20 / 5.4 + 0.035),
        (-3.17, -6.53, 1.34 + (0.48 - 1.34) * 4.23 / 5.4 + 0.035),
    ]
    tk = [(5.15, 4.91, 1.918), (1.88, 4.91, 1.918)]
    for name, points, state, color in (
        ("sh", sh, w["south"], PALETTE[1]),
        ("tk", tk, w["north"], PALETTE[1]),
        (
            "upper",
            [(x + 0.38, y, z) for x, y, z in upper_arrow],
            w["southbound"],
            PALETTE[0],
        ),
        (
            "lower",
            [(x, y - 0.39, z) for x, y, z in lower_arrow],
            w["eastbound"],
            PALETTE[2],
        ),
    ):
        for suffix, at in zip(
            ("in", "out"), points if state else points[::-1], strict=True
        ):
            s.mark(f"{name}_{suffix}", at, color, 0.13)
    s.mark(
        "q_lip",
        (-2.82, -4.72, upper_destination[2] + 0.18),
        PALETTE[1],
        0.11,
        face="front",
    )
    s.mark("q_upper", (-2.82, -5.36, 1.52), PALETTE[0], 0.11, face="front")
    s.mark("q_lower", (-2.82, -5.36, 0.66), PALETTE[2], 0.11, face="front")
    s.mark(
        "r_lip",
        (4.635, -0.61, lower_destination[2] + 0.175),
        PALETTE[1],
        0.11,
        face="front",
    )
    s.mark("r_upper", (5.5, -0.65, 1.425), PALETTE[0], 0.11, face="front")
    s.mark("r_lower", (5.5, -0.65, 0.575), PALETTE[2], 0.11, face="front")
    for letter, (x, y, z) in (
        ("S", (-2.79, -5.79, 1.64)),
        ("H", (-2.91, -5.19, 0.755)),
        ("D", (6.05, -0.69, 1.43)),
        ("B", (6.05, -0.69, 0.64)),
    ):
        s.box(
            (x, y + 0.065, z - 0.045),
            (0.36, 0.13, 0.32),
            DARK,
            "Visible stacked sill tag",
        )
        s.label(letter, (x, y - 0.012, z), 0.22, face="front", color=PALETTE[6])

    for x, y, z in (
        (S[0], S[1] + 0.62, S[2]),
        (A[0], A[1] - 0.53, A[2]),
        (K[0] + 0.45, 3.20, 1.88),
        (K[0] - 0.44, -1.35, 1.88),
        (5.5, 0.54, 1.25),
        (-1.52, -5.73, 1.34),
        (-3.62, 1.2, 0.86),
        (0.9, 0.43, 0.86),
        (3.0, 3.61, 1.56),
    ):
        support(s, x, y, z)
    for x, y, wid in (
        (-7.4, -8, 1.1),
        (-9.4, -5, 1),
        (-0.14, -7, 1.25),
        (6.9, 2.7, 1.15),
        (1.12, 2.15, 0.9),
    ):
        s.clutter((x, y, 0.28), size=(wid, 0.54, 0.62))

    # Separate unlettered records room.
    s.floor((9.23, -7.6), (3.5, 2.4), 0.1, BASE)
    for x in (8.1, 9.3, 10.41):
        s.clutter((x, -7.67, 0.48), size=(0.61, 0.58, 0.78))
    s.box((9.23, -8.42, 0.43), (1.65, 0.33, 0.64), TIMBER, "Records room low divider")
    s.shot((-5.46, -7.0, 17), (-5.46, -7.0, 0.20), 10.7, "sh_in", "sh_out", yaw=0)
    s.shot((2.66, 3.12, 20), (2.66, 3.12, 0.30), 13.8, "tk_in", "tk_out", yaw=0)
    s.shot(
        (-0.44, 0.20, 18),
        (-0.44, 0.20, 0.4),
        9.9,
        "upper_in",
        "upper_out",
        "lower_in",
        "lower_out",
        yaw=0,
    )
    s.shot((-14, -9.0, 1.68), (-2.0, -4.25, 1.68), 5.25, "q_lip", "q_upper", "q_lower")
    s.shot((4.65, -15, 1.50), (4.65, 0, 1.50), 5.30, "r_lip", "r_upper", "r_lower")
    s.shot((9.3, -7.7, 8), (9.3, -7.7, 0.4), 4.2, yaw=0)
    return s


def audit(e: Record) -> Record:
    joins = {}
    for shot, fork in (("4", "q"), ("5", "r")):
        row = e[shot]
        z = point(row, f"{fork}_lip")[1]
        alternatives = [point(row, f"{fork}_{k}")[1] for k in ("lower", "upper")]
        gaps = [abs(z - other) for other in alternatives]
        if min(gaps) + 6 > 18 or max(gaps) - 6 < 40:
            raise ValueError(f"Unresolved true landing for {fork}: {gaps}.")
        joins[fork] = {
            "chosen": gaps.index(min(gaps)),
            "gap_bounds_px": [[max(0, value - 6), value + 6] for value in gaps],
        }
    return joins


def decode(e: Record) -> dict[str, int]:
    joins = audit(e)
    pairs = (
        ("south", "1", "sh", 0, 1),
        ("north", "2", "tk", 0, -1),
        ("southbound", "3", "upper", 1, 1),
        ("eastbound", "3", "lower", 0, 1),
    )
    verdict = {}
    for field, shot, arrow_name, dim, sense in pairs:
        row = e[shot]
        distance = sense * (
            point(row, f"{arrow_name}_out")[dim] - point(row, f"{arrow_name}_in")[dim]
        )
        if abs(distance) <= 12:
            raise ValueError(f"The arrow direction is not separated for {field}.")
        verdict[field] = int(distance > 0)
    return verdict | {
        "upper": joins["q"]["chosen"],
        "lower": joins["r"]["chosen"],
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": PUBLIC, "twin": TWIN}, drawing, answer)
