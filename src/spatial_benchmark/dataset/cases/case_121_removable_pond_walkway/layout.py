"""A keyed two-foot plank must seat in a three-dimensional pair of bearings."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("dx", "dy", *(f"{a}{k}" for a in "ABCD" for k in ("x", "y", "z")))
PLAN_WIDTH = 20.5
BASE_WORLD = dict(
    zip(FIELDS, (4, 1, 4, -1, 0, 4, 1, 0, 4, -1, 1, 4, 1, 0), strict=True)
)
TWIN_WORLD = {**BASE_WORLD, "Cz": 0}
CONTROLS = {
    "level_coping": (TWIN_WORLD, "AC"),
    "mirror_coping": ({**BASE_WORLD, "By": -1}, "AB"),
    "reflected_plank": ({**BASE_WORLD, "dy": -1}, "BD"),
}


def answer(w: dict[str, int]) -> str:
    # The top-down image looks at the feet. Turning the board feet down while
    # keeping the triangular key pointed across the pond reverses its lateral axis.
    fitted_offset = (w["dx"], -w["dy"], 0)
    return "".join(
        a for a in "ABCD" if (w[f"{a}x"], w[f"{a}y"], w[f"{a}z"]) == fitted_offset
    )


def key(s: Space, x: float, y: float, z: float) -> None:
    for n, (dx, dy) in enumerate(((0.25, 0.0), (-0.12, 0.22), (-0.12, -0.22))):
        s.beam(
            (x + dx, y + dy, z),
            (
                x + ((0.25, -0.12, -0.12)[(n + 1) % 3]),
                y + ((0.0, 0.22, -0.22)[(n + 1) % 3]),
                z,
            ),
            0.085,
            PALETTE[1],
            "Triangular locating socket",
        )


def draw(w: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (23.0, 20.0), -0.60, (112, 134, 124))
    s.floor((0.0, 0.9), (4.0, 14.6), -0.39, (65, 128, 133))
    plank_x = -9.1
    plank_y = -8.4
    s.floor((-7.0, plank_y), (6.9, 2.35), 0.0, TIMBER)
    s.beam(
        (plank_x - 0.48, plank_y - 0.21, 0.19),
        (plank_x + w["dx"] + 0.48, plank_y + 0.96 * w["dy"] + 0.16, 0.19),
        0.48,
        STONE,
        "Removed rigid plank, feet up",
    )
    key(s, plank_x, plank_y, 0.43)
    s.cylinder(
        (plank_x + w["dx"], plank_y + 0.96 * w["dy"], 0.43),
        0.20,
        0.085,
        BASE,
        "Round rear foot",
    )
    s.mark("plank0", (plank_x, plank_y, 0.49), PALETTE[1], 0.115)
    s.mark(
        "plank1", (plank_x + w["dx"], plank_y + 0.96 * w["dy"], 0.49), PALETTE[1], 0.115
    )
    for i, a in enumerate("ABCD"):
        y = -4.6 + 3.55 * i
        far_z = w[f"{a}z"] * 0.71
        offset_y = w[f"{a}y"] * 0.96
        s.floor((-3.64, y), (3.48, 2.7), 0.0, STONE)
        s.floor((3.64, y + offset_y), (3.48, 1.41), far_z, STONE)
        x = -2 + w[f"{a}x"]
        s.box((-2.0, y, 0.058), (0.65, 0.67, 0.11), BASE, "Near socket bed")
        key(s, -2.0, y, 0.141)
        s.mark(f"{a}near", (-2.0, y, 0.185), PALETTE[i], 0.122)
        s.cylinder(
            (x, y + offset_y, far_z + 0.073), 0.33, 0.144, TIMBER, "Far socket bearing"
        )
        s.cylinder((x, y + offset_y, far_z + 0.158), 0.20, 0.051, BASE, "Far cup")
        s.mark(f"{a}far", (x, y + offset_y, far_z + 0.193), PALETTE[i], 0.121)
        s.label(a, (-3.01, y, 0.035), 0.49)
        # The elevation pair is carried by the same two footing beds.
        s.box((-2.0, y - 0.59, 0.27), (0.22, 0.22, 0.47), BASE, "Near elevation brace")
        s.box(
            (x, y + offset_y - 0.58, far_z + 0.27),
            (0.22, 0.20, 0.47),
            BASE,
            "Far elevation brace",
        )
        s.beam(
            (-2.0, y - 0.65, 0.35),
            (-2.0, y - 0.65, 1.37),
            0.075,
            TIMBER,
            "Height flag mounted on near cup",
        )
        s.beam(
            (x, y + offset_y - 0.65, far_z + 0.35),
            (x, y + offset_y - 0.65, far_z + 1.37),
            0.075,
            TIMBER,
            "Height flag mounted on far cup",
        )
        s.mark(f"{a}near_face", (-2.0, y - 0.76, 1.34), PALETTE[i], 0.116, face="front")
        s.mark(
            f"{a}far_face",
            (x, y + offset_y - 0.76, far_z + 1.34),
            PALETTE[i],
            0.116,
            face="front",
        )
        s.clutter((-4.45, y + 0.78, 0.32), size=(0.56, 0.44, 0.64))
        s.clutter((4.86, y + offset_y, 0.27), color=BASE, size=(0.56, 0.58, 0.58))
    s.floor((7.1, 4.9), (4.9, 2.4), 0.0, TIMBER)
    s.beam((5.78, 4.9, 0.19), (8.44, 4.9, 0.19), 0.41, STONE, "Short spare plank")
    s.cylinder((6.02, 4.9, 0.47), 0.19, 0.17, BASE, "Plain spare peg")
    s.shot(
        (-7.28, plank_y + 0.36, 9.0),
        (-7.28, plank_y + 0.36, 0.03),
        6.48,
        "plank0",
        "plank1",
    )
    s.shot(
        (0.0, 0.52, 25.0),
        (0.0, 0.52, 0.0),
        PLAN_WIDTH,
        *(f"{a}{v}" for a in "ABCD" for v in ("near", "far")),
    )
    s.shot(
        (20.6, -18.0, 2.0),
        (0.0, 0.65, 2.0),
        19.8,
        *(f"{a}{v}_face" for a in "ABCD" for v in ("near", "far")),
    )
    s.shot((7.1, 2.8, 7.0), (7.1, 4.9, 0.3), 6.2)
    return s


def decode(e: Record) -> dict[str, int]:
    p0, p1 = (point(e["1"], f"plank{k}") for k in (0, 1))
    result = {
        "dx": round((p1[0] - p0[0]) * 6.48 / 1120),
        "dy": round((p0[1] - p1[1]) * 6.48 / 1120),
    }
    for a in "ABCD":
        p0, p1 = (point(e["2"], f"{a}{k}") for k in ("near", "far"))
        f0, f1 = (point(e["3"], f"{a}{k}_face") for k in ("near", "far"))
        result.update(
            {
                f"{a}x": round((p1[0] - p0[0]) * PLAN_WIDTH / 1120),
                f"{a}y": round((p0[1] - p1[1]) * PLAN_WIDTH / 1120),
                f"{a}z": int(f0[1] - f1[1] > 19),
            }
        )
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
