"""Linked garden paths with hinge stops and a grade-separated crossing."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    paint,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("first", "second", "join", *(f"end{i}" for i in range(4)))
BASE_WORLD = dict(first=0, second=1, join=0, end0=0, end1=1, end2=2, end3=3)
TWIN_WORLD = {**BASE_WORLD, "first": 1}
CONTROLS = {
    "reverse_near_stop": (TWIN_WORLD, "ABD"),
    "reverse_far_stop": ({**BASE_WORLD, "second": 0}, "A"),
    "walkable_junction": ({**BASE_WORLD, "join": 1}, "ACD"),
    "different_terminal": ({**BASE_WORLD, "end2": 3, "end3": 2}, "AC"),
}


def answer(w: dict[str, int]) -> str:
    routes = (1, w["first"], w["join"] and w["second"], w["second"])
    return "".join(
        sorted("ABCD"[w[f"end{i}"]] for i, opened in enumerate(routes) if opened)
    )


def gate(s: Space, x: float, y: float, positive: int, key: str) -> None:
    left = (x, y - 0.78, 0.58)
    right = (x, y + 0.78, 0.58)
    for p in (left, right):
        s.box(p, (0.21, 0.24, 1.18), TIMBER, "Gate post")
    for z in (0.27, 0.65, 0.88):
        s.box((x, y, z), (0.10, 1.31, 0.11), BASE, "See-through gate leaf")
    for j in range(-2, 3):
        s.box((x, y + j * 0.26, 0.58), (0.088, 0.051, 0.86), BASE, "Gate picket")
    for z in (0.24, 0.82):
        s.cylinder((x, y - 0.67, z), 0.09, 0.07, PALETTE[5], "Hinge pin")
    stop = x - 0.30 if positive else x + 0.30
    s.box(
        (stop, y + 0.53, 0.53), (0.49, 0.22, 0.51), PALETTE[1], "Fixed gate stop wing"
    )
    s.cylinder((stop, y + 0.54, 0.83), 0.09, 0.04, PALETTE[5], "Bolted stop")
    s.beam(
        (x, y - 0.66, 0.65), (x, y - 0.66, 1.17), 0.10, BASE, "Extended hinge stanchion"
    )
    s.mark(f"{key}hinge", (x, y - 0.66, 1.18), PALETTE[5], 0.114)
    s.mark(f"{key}stop", (stop, y + 0.54, 0.86), PALETTE[1], 0.111)


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (21.0, 19.0), -0.22, (128, 146, 99))
    s.floor((-7.2, 0.0), (2.5, 10.4), 0.0, (189, 173, 138))
    for i, (y, route) in enumerate(((4.65, 0), (0.0, 1), (-4.65, 3))):
        label = "ABCD"[w[f"end{route}"]]
        color = (193, 172, 143) if i != 1 else (162, 171, 142)
        s.floor((-0.45, y), (14.5, 1.72), 0.01 + i * 0.005, color)
        for loc in (-5.0, -1.3, 5.0):
            s.clutter((loc, y + 1.08, 0.27), color=TIMBER, size=(0.58, 0.42, 0.53))
        s.box(
            (6.82, y, 0.044),
            (0.66, 1.04, 0.048),
            PALETTE["ABCD".index(label)],
            "Exit mat",
        )
        s.label(label, (6.83, y, 0.076), 0.54, color=PALETTE[6])
        s.mark(f"end{route}", (6.81, y + 0.30, 0.085), PALETTE[w[f"end{route}"]], 0.14)
    for i in range(6):
        s.box(
            (-7.22 + (i - 2.5) * 0.22, 0.0, 0.035),
            (0.14, 1.60, 0.07),
            PALETTE[6],
            "Striped entry mat",
        )
    gate(s, -4.43, 0.0, w["first"], "near")
    gate(s, -0.77, -4.65, w["second"], "far")
    x = 2.62
    z = 1.87 if not w["join"] else 0.03
    s.floor((x, -3.42), (1.53, 6.90), z, TIMBER)
    for dx in (-0.70, 0.70):
        s.beam(
            (x + dx, -6.75, z + 0.50),
            (x + dx, -0.07, z + 0.50),
            0.095,
            BASE,
            "Elevated footbridge rail",
        )
        for y in (-6.58, -5.65, -3.72, -2.13, -0.24):
            s.beam(
                (x + dx, y, 0.0),
                (x + dx, y, z + 0.47),
                0.085,
                BASE,
                "Bridge support post",
            )
    s.floor((x + 1.53, -0.28), (4.6, 1.52), z - 0.009, TIMBER)
    s.box(
        (4.88, -0.32, z + 0.036),
        (0.67, 0.86, 0.052),
        PALETTE[w["end2"]],
        "Raised exit mat",
    )
    s.label("ABCD"[w["end2"]], (4.88, -0.32, z + 0.072), 0.49, color=PALETTE[6])
    s.mark("end2", (4.88, -0.047, z + 0.083), PALETTE[w["end2"]], 0.14)
    s.box(
        (x - 0.49, -4.66, 0.15), (0.23, 0.22, 0.31), BASE, "Low deck rail marker base"
    )
    s.mark("low", (x - 0.49, -4.81, 0.25), PALETTE[6], 0.119, face="front")
    s.box(
        (x + 0.49, -4.67, z + 0.15),
        (0.23, 0.22, 0.31),
        BASE,
        "Raised deck rail marker base",
    )
    s.mark("high", (x + 0.49, -4.82, z + 0.25), PALETTE[6], 0.119, face="front")
    s.floor((-4.02, 7.43), (6.55, 2.1), 0.02, (164, 163, 135))
    gate(s, -3.82, 7.43, 1, "spare")
    s.box(
        (-3.1, 7.78, 0.15), (0.58, 0.12, 0.27), PALETTE[5], "Wide spare gate kick plate"
    )
    for x in (-7.5, -5.21, -2.15, 1.25, 5.42):
        s.clutter((x, 6.26, 0.59), color=(124, 87, 48), size=(0.62, 0.62, 1.15))
    s.shot((-5.15, -1.67, 15.0), (-5.15, 0.0, 0.0), 9.8, "nearhinge", "nearstop")
    s.shot((-1.27, -5.15, 15.0), (-1.27, -4.57, 0.0), 13.0, "farhinge", "farstop")
    s.shot((2.64, -15.0, 4.25), (2.64, -4.08, 0.84), 5.7, "low", "high")
    s.shot((8.3, 0.0, 23.0), (8.3, 0.0, 0.0), 16.0, *(f"end{i}" for i in range(4)))
    s.shot((-4.1, 6.70, 9.3), (-4.1, 7.46, 0.3), 6.6)
    return s


def decode(e: Record) -> dict[str, int]:
    def check(shot: Record, key: str) -> int:
        return int(point(shot, f"{key}stop")[0] < point(shot, f"{key}hinge")[0])

    return {
        "first": check(e["1"], "near"),
        "second": check(e["2"], "far"),
        "join": int(point(e["3"], "low")[1] - point(e["3"], "high")[1] < 52),
        **{f"end{i}": paint(e["4"], f"end{i}") for i in range(4)},
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
