"""A linked guide selects two upper routes and a lower cart passes beneath."""

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    BASE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    paint,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("arm", "hand", "under", "out0", "out1", "out2", "out3")
BASE_WORLD = dict(zip(FIELDS, (1, 0, 1, 0, 1, 2, 3), strict=True))
TWIN_WORLD = {**BASE_WORLD, "arm": 0}
CONTROLS = {
    "opposite_guide": (TWIN_WORLD, "ACD"),
    "mirror_key": ({**BASE_WORLD, "hand": 1}, "ACD"),
    "upper_join": ({**BASE_WORLD, "under": 0}, "ABC"),
    "swapped_outlets": ({**BASE_WORLD, "out0": 3, "out3": 0}, "ABC"),
}


def answer(w: dict[str, int]) -> str:
    middle = w["arm"] ^ w["hand"]
    selected = (middle, 2, 3 if w["under"] else 0)
    return "".join(sorted("ABCD"[w[f"out{n}"]] for n in set(selected)))


def rail(
    s: Space,
    points: tuple[tuple[float, float, float], ...],
    color: tuple[int, int, int] = TIMBER,
) -> None:
    for a, b in zip(points, points[1:]):
        s.beam(a, b, 0.28, color, "Track guide")
        for dy in (-0.16, 0.16):
            s.beam(
                (a[0], a[1] + dy, a[2] + 0.08),
                (b[0], b[1] + dy, b[2] + 0.08),
                0.038,
                BASE,
                "Wheel edge",
            )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (23.0, 15), -0.25, (146, 154, 132))
    s.floor((-5.0, 0.0), (8.9, 9.7), 0.03, STONE)
    s.floor((6.6, 0.0), (8.3, 12.8), 0.035, STONE)
    s.box(
        (-3.0, 0.0, 1.55), (0.44, 9.75, 3.1), BASE, "Separator wall between guide sides"
    )
    open_lane = w["arm"] ^ w["hand"]
    routes = (-4.7, -1.6, 1.65, 4.7)
    x = -3.05
    for y in (-1.5, 1.5):
        s.beam((x - 1.08, y, 2.18), (x + 1.02, y, 2.18), 0.24, BASE, "Guide shaft")
        s.cylinder((x - 0.79, y, 2.40), 0.23, 0.22, PALETTE[6], "Single ring nut")
        for off in (-0.49, 0.49):
            s.box(
                (x - 1.15, y + off, 2.1),
                (0.28, 0.13, 0.22),
                STONE,
                "Paired travel stop",
            )
    arm_y = -1.5 + (0.48 if w["arm"] else -0.48)
    s.beam(
        (x - 1.12, -1.5, 2.31),
        (x - 1.42, arm_y, 2.65),
        0.16,
        PALETTE[1],
        "Selector lever",
    )
    s.mark("arm", (x - 1.42, arm_y, 2.75), PALETTE[1], 0.12)
    s.mark("origin", (x - 1.11, -1.5, 2.5), PALETTE[5], 0.12)
    key_y = 1.5 + (0.43 if w["hand"] else -0.43)
    s.box(
        (x + 0.73, key_y, 2.36), (0.30, 0.19, 0.18), PALETTE[1], "Asymmetric key flat"
    )
    s.mark("key", (x + 0.73, key_y, 2.47), PALETTE[1], 0.12)
    s.mark("socket", (x + 0.46, 1.50, 2.42), PALETTE[5], 0.12)
    s.beam(
        (x + 0.65, -1.5, 2.18),
        (x + 0.65, 1.5, 2.18),
        0.15,
        BASE,
        "Common switch return arm",
    )
    for in_y, y_target, sign in ((-1.5, routes[open_lane], -1), (1.5, routes[2], 1)):
        rail(s, ((-9.0, in_y, 1.53), (-3.39, in_y, 1.36), (-2.73, in_y, 1.36)))
        s.box((-8.2, in_y - 0.33, 1.54), (0.68, 0.58, 0.24), PALETTE[1], "Input cart")
        s.beam(
            (-2.69, in_y, 1.37),
            (-1.75, in_y + 0.30 * sign, 1.32),
            0.28,
            PALETTE[1],
            "Active guide tongue",
        )
        s.beam(
            (-2.51, in_y, 1.48),
            (-2.51, in_y, 2.20),
            0.098,
            PALETTE[1],
            "Shaft collar drops to active guide tongue",
        )
        rail(
            s,
            (
                (-1.75, in_y + 0.30 * sign, 1.32),
                (2.6, y_target, 1.03),
                (8.4, y_target, 0.42),
            ),
        )
    unchosen = routes[1 - open_lane]
    rail(
        s, ((-0.13, unchosen, 1.22), (3.4, unchosen, 0.87), (8.4, unchosen, 0.42)), BASE
    )
    p = (3.1, 1.63, 0.55 if w["under"] else 1.37)
    q = (3.1, 1.63, 1.30)
    rail(s, ((-8.4, 4.7, 0.95), (-3.36, 4.7, 0.85), (p[0], p[1], p[2])))
    if w["under"]:
        rail(s, (p, (4.35, 4.7, 0.43), (8.4, 4.7, 0.38)))
    else:
        rail(s, (p, (4.35, -4.70, 0.91), (8.4, -4.70, 0.42)))
    rail(s, ((1.6, 1.63, 1.45), q, (4.35, 1.63, 1.20)), BASE)
    s.box((-8.2, 4.70, 1.01), (0.67, 0.50, 0.24), PALETTE[1], "Third input cart")
    s.cylinder((-8.40, 4.48, 0.93), 0.19, 0.10, BASE, "Third trolley wheel")
    s.cylinder((-7.98, 4.48, 0.93), 0.19, 0.10, BASE, "Third trolley wheel")
    s.mark("upper", (2.76, 1.45, 1.44), PALETTE[0], 0.14, face="front")
    s.mark("lower", (3.47, 1.45, p[2] + 0.20), PALETTE[2], 0.14, face="front")
    for k, y in enumerate(routes):
        idx = w[f"out{k}"]
        s.box((9.0, y, 0.25), (1.19, 1.17, 0.50), PALETTE[idx], "Collecting box")
        s.box((8.5, y, 0.54), (0.11, 1.02, 0.13), BASE, "Bin lip")
        s.label("ABCD"[idx], (9.05, y, 0.512), 0.58, color=PALETTE[6])
        s.mark(f"bin{k}", (9.10, y + 0.34, 0.52), PALETTE[idx], 0.17)
        s.clutter((10.0, y + 0.54, 0.33), size=(0.45, 0.58, 0.63))
    s.floor((-9.2, -5.5), (3.15, 3.1), 0.018, TIMBER)
    s.beam((-10.0, -5.52, 0.22), (-8.25, -5.52, 0.22), 0.22, BASE, "Spare link")
    for x in (-9.93, -8.4):
        s.cylinder((x, -5.52, 0.35), 0.22, 0.21, PALETTE[6], "Twin ring lugs")
    s.shot((-4.7, -1.5, 14.0), (-4.7, -1.5, 1.0), 6.4, "arm", "origin")
    s.shot((-0.9, 0.2, 14.0), (-0.9, 0.2, 1.0), 7.6, "key", "socket")
    s.shot((3.1, -11.0, 3.0), (3.1, 1.63, 0.95), 7.5, "upper", "lower")
    s.shot((8.1, 0.36, 21.0), (8.1, 0.36, 0.2), 17.2, *(f"bin{k}" for k in range(4)))
    s.shot((-10.6, -6.4, 6.0), (-9.2, -5.5, 0.2), 4.6)
    return s


def decode(e: Record) -> dict[str, int]:
    return {
        "arm": int(point(e["1"], "arm")[1] < point(e["1"], "origin")[1]),
        "hand": int(point(e["2"], "key")[1] < point(e["2"], "socket")[1]),
        "under": int(point(e["3"], "lower")[1] - point(e["3"], "upper")[1] > 45),
        **{f"out{k}": paint(e["4"], f"bin{k}") for k in range(4)},
    }


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
