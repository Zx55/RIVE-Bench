"""A continuous set of corridors surrounds a locked loading threshold."""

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

FIELDS = ("lock", "returns", "near", "out", "forward", "exit_only")
BASE_WORLD = dict(lock=1, returns=3, near=1, out=1, forward=1, exit_only=1)
TWIN_WORLD = {**BASE_WORLD, "returns": 2}
CONTROLS = {
    "near_vestibule": (TWIN_WORLD, "ACD"),
    "reversed_transfer": (BASE_WORLD | {"forward": 0}, "ABCD"),
    "flattened_store_exit": (BASE_WORLD | {"exit_only": 0}, "A"),
    "reopened_loading_door": ({**BASE_WORLD, "lock": 0}, "D"),
    "sealed_return": ({**BASE_WORLD, "near": 0}, "ABCD"),
    "open_back_store": ({**BASE_WORLD, "out": 0}, "A"),
}


def answer(w: dict[str, int]) -> str:
    edges = [
        (a, b, tag) for i, tag in enumerate("ABCD") for a, b in ((i, i + 1), (i + 1, i))
    ]
    if not w["lock"]:
        edges.append((0, 3, "X"))
    if w["near"]:
        edges.extend(((1, 5, "R"), (5, 1, "R")))
    returned = w["returns"]
    edges.append((5, returned, "F") if w["forward"] else (returned, 5, "F"))
    edges.append((4, 5, "E"))
    if not w["exit_only"]:
        edges.append((5, 4, "E"))
    if not w["out"]:
        edges.append((3, 4, "S"))
    result = []
    for seal in "ABCD":
        queue = deque([0])
        seen = set()
        while queue:
            room = queue.popleft()
            if room in seen:
                continue
            seen.add(room)
            for a, b, door in edges:
                if door != seal and room == a:
                    queue.append(b)
        if 4 not in seen:
            result.append(seal)
    return "".join(result)


def corridor(
    s: Space,
    a: tuple[float, float],
    b: tuple[float, float],
    color: tuple[int, int, int],
    *,
    wall: float = 0.60,
    level: float = 0,
) -> None:
    x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    width = 1.56
    s.floor(
        (x, y),
        (max(width, abs(a[0] - b[0])), max(width, abs(a[1] - b[1]))),
        level + (0.006 if a[1] == b[1] else 0.012),
        color,
    )
    for side in (-1, 1):
        if a[1] == b[1]:
            s.box(
                (x, y + side * width / 2, level + wall / 2),
                (max(0.30, abs(a[0] - b[0]) - 1.62), 0.18, wall),
                BASE,
                "Corridor side wall",
            )
        else:
            s.box(
                (x + side * width / 2, y, level + wall / 2),
                (0.18, max(0.30, abs(a[1] - b[1]) - 1.62), wall),
                BASE,
                "Corridor side wall",
            )


def threshold(
    s: Space,
    x: float,
    y: float,
    letter: str,
    idx: int,
    is_shut: bool = False,
) -> None:
    for side in (-1, 1):
        s.box(
            (x, y + side * 0.74, 0.44), (0.24, 0.17, 0.89), TIMBER, "Recessed door jamb"
        )
    s.box((x, y, 0.052), (0.56, 1.35, 0.064), PALETTE[idx], "Door identification mat")
    s.label(letter, (x, y, 0.092), 0.39, color=PALETTE[6])
    if is_shut:
        s.box((x - 0.2, y, 0.42), (0.19, 1.35, 0.78), PALETTE[3], "Shut door leaf")
        for offset in (-0.32, 0.32):
            s.box(
                (x - 0.31, y + offset, 0.44),
                (0.08, 0.07, 0.68),
                PALETTE[6],
                "Door crossbar",
            )


def arrow(s: Space, a: tuple[float, float], b: tuple[float, float], z: float) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    scale = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / scale, dy / scale
    s.beam((*a, z), (*b, z), 0.075, PALETTE[6], "One-way painted shaft")
    for side in (-1, 1):
        end = (b[0] - 0.22 * ux + side * 0.15 * uy, b[1] - 0.22 * uy - side * 0.15 * ux)
        s.beam((*end, z), (*b, z), 0.075, PALETTE[6], "One-way painted head")


def ramp(s: Space, x: float, y0: float, y1: float, z0: float, z1: float) -> None:
    pitch = 0.123
    for i in range(11):
        u = x + (i - 5) * pitch
        s.beam(
            (u, y0, z0 - 0.063),
            (u, y1, z1 - 0.063),
            0.126,
            (158, 143, 115),
            "Inclined deck plank",
        )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    main = ((-13.0, 0.0), (-7.0, 0.0), (0.0, 0.0), (7.0, 0.0), (13.0, 0.0))
    for i, (x, y) in enumerate(main):
        color = (159, 173, 164) if i != 4 else (102, 139, 164)
        s.floor((x, y), (3.4, 3.5), 0.02, color)
        # Low curb walls deliberately show the passage mouths between zones.
        for dx in (-1.5, 1.5):
            s.box(
                (x + dx, y + 1.62, 0.34),
                (0.30, 0.22, 0.64),
                STONE,
                "Threshold corner return",
            )
            s.clutter((x + dx * 0.77, y - 1.20, 0.25), size=(0.46, 0.54, 0.5))
    s.label("YARD", (-13.0, 0.0, 0.04), 0.58)
    s.label("BLUE STORE", (13.0, 0.0, 0.045), 0.47, color=PALETTE[6])
    for i, (a, b) in enumerate(zip(main, main[1:])):
        corridor(s, a, b, STONE)
        threshold(s, (a[0] + b[0]) / 2, 0.0, "ABCD"[i], i)
    outlet = main[w["returns"]]
    corridor(s, (-7.0, 1.6), (-7.0, 5.95), (158, 143, 115))
    ramp(s, -7.0, 3.4, 5.94, 0.020, 0.885)
    corridor(s, (-7.0, 6.0), (13.0, 6.0), (158, 143, 115), level=0.87, wall=0.35)
    for index, x in enumerate((0.0, 7.0)):
        corridor(s, (x, 4.55), (x, 1.6), (158, 143, 115))
        for side in (-1, 1):
            s.box(
                (x + side * 0.65, 4.61, 0.36),
                (0.2, 0.32, 0.72),
                TIMBER,
                "Vestibule jamb",
            )
        s.box(
            (x, 4.59, 0.055),
            (0.55, 1.35, 0.068),
            PALETTE[2 + 2 * index],
            "Vestibule threshold stripe",
        )
        z = 0.065 if x == outlet[0] else 0.80
        ramp(s, x, 5.96, 4.57, 0.886, z)
        s.mark(
            f"lip{index}", (x - 0.22, 4.45, z + 0.12), PALETTE[1], 0.13, face="front"
        )
        s.mark(f"floor{index}", (x + 0.31, 4.45, 0.185), PALETTE[6], 0.13, face="front")
    for x in (-6.45, -5.68, -0.45, 0.45, 6.55, 7.45):
        s.box((x, 6.0, 0.935), (0.18, 0.19, 0.06), PALETTE[7], "Offset sill inset")
    df = -1 if w["forward"] else 1
    for x in (0.0, 7.0):
        s.box((x, 5.76, 0.85), (1.34, 0.78, 0.12), BASE, "Fitted one-way gate mat")
        arrow(s, (x, 5.76), (x, 5.76 + df * 0.35), 0.933)
        s.label("ONE WAY", (x + 0.38, 5.74, 0.920), 0.15)
    s.mark("transfer_origin", (7.0, 5.76, 0.966), PALETTE[1], 0.11)
    s.mark("transfer_head", (7.0, 5.76 + df * 0.35, 0.966), PALETTE[1], 0.11)
    s.mark("fork", (-7.0, 2.42, 0.075), PALETTE[1 if w["near"] else 5], 0.18)
    if not w["near"]:
        s.box((-7.0, 2.72, 0.33), (1.4, 0.19, 0.65), BASE, "Sealed side vestibule")
    for a, b in (
        ((-13.0, -1.6), (-13.0, -5.0)),
        ((-13.0, -5.0), (7.0, -5.0)),
        ((7.0, -5.0), (7.0, -1.6)),
    ):
        corridor(s, a, b, (122, 142, 156))
    threshold(s, -10.2, -5.0, "X", 5, bool(w["lock"]))
    s.mark("lock", (-10.68, -5.25, 0.22), PALETTE[3 if w["lock"] else 5], 0.20)
    s.mark("store", (13.08, 0.75, 0.12), PALETTE[0 if w["out"] else 5], 0.22)
    ramp(s, 13.0, 1.66, 5.95, 0.032, 0.886)
    s.box((10.45, 6.0, 0.915), (1.55, 1.25, 0.08), BASE, "One-way store exit badge")
    s.mark("exit_origin", (10.62, 6.0, 1.010), PALETTE[2], 0.11)
    s.mark("exit_head", (10.05, 6.0, 1.010), PALETTE[2], 0.11)
    arrow(s, (10.62, 6.0), (10.05, 6.0), 0.968)
    s.label("EXIT ONLY", (10.48, 6.46, 0.98), 0.25)
    s.floor((13.0, 8.55), (4.1, 2.4), 0.02, (110, 137, 156))
    s.box((13.30, 8.55, 0.32), (1.25, 1.1, 0.62), BASE, "Square latched storage trunk")
    s.box((13.30, 8.55, 0.66), (0.28, 0.27, 0.11), PALETTE[6], "Square latch")
    for x in (11.3, 12.7, 14.7):
        s.clutter((x, 9.26, 0.29), size=(0.58, 0.46, 0.58))
    s.shot((-10.8, -4.9, 21.0), (-10.8, -2.0, 0.0), 10.8, "lock")
    s.shot((-5.05, 1.85, 21.0), (-5.05, 2.8, 0.0), 11.8, "fork")
    s.shot(
        (3.5, -1.0, 2.68), (3.5, 4.45, 0.69), 13.2, "lip0", "floor0", "lip1", "floor1"
    )
    s.shot((7.7, -2.4, 21.0), (7.7, 0.08, 0.0), 15.4, "store")
    s.shot((13.0, 7.6, 8.0), (13.0, 8.55, 0.3), 5.1)
    s.shot(
        (5.7, 5.64, 18.0),
        (5.7, 5.64, 0.8),
        14.9,
        "transfer_origin",
        "transfer_head",
        "exit_origin",
        "exit_head",
        yaw=0.0,
    )
    return s


def decode(e: Record) -> dict[str, int]:
    third = e["3"]
    gaps = [
        abs(point(third, f"lip{i}")[1] - point(third, f"floor{i}")[1]) for i in range(2)
    ]
    if min(gaps) + 6 > 18 or max(gaps) - 6 < 36:
        raise ValueError(f"Which landing is joined remains ambiguous: {gaps}")
    gate = e["6"]
    forward = point(gate, "transfer_head")[1] - point(gate, "transfer_origin")[1]
    exit_only = point(gate, "exit_origin")[0] - point(gate, "exit_head")[0]
    if min(abs(forward), abs(exit_only)) <= 8:
        raise ValueError(
            f"Unresolved handed gate or exit arrow: {(forward, exit_only)}"
        )
    return {
        "lock": int(paint(e["1"], "lock") == 3),
        "returns": 2 if gaps[0] < gaps[1] else 3,
        "near": int(paint(e["2"], "fork") == 1),
        "out": int(paint(e["4"], "store") == 0),
        "forward": int(forward > 0),
        "exit_only": int(exit_only > 0),
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
