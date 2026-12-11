"""A finite radial handle sweeps between two fixed stops."""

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

FIELDS = ("sx", "sy", "inner", "outer", *(f"{a}{k}" for a in "ABCD" for k in "xzh"))
BASE_WORLD = dict(
    zip(FIELDS, (2, 0, 16, 33, 22, 6, 0, 14, 19, 1, 5, 25, 0, 19, 20, 0), strict=True)
)
TWIN_WORLD = {**BASE_WORLD, "sy": 1}
CONTROLS = {
    "later_stop": (TWIN_WORLD, "CD"),
    "lower_knob": ({**BASE_WORLD, "Bh": 0}, "ABCD"),
    "inner_knob": ({**BASE_WORLD, "Dx": 4, "Dz": 5}, "AC"),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        a
        for a in "ABCD"
        if w["inner"] ** 2 < w[f"{a}x"] ** 2 + w[f"{a}z"] ** 2 < w["outer"] ** 2
        and w["sx"] * w[f"{a}z"] > w["sy"] * w[f"{a}x"]
        and w[f"{a}x"] > 0
        and not w[f"{a}h"]
    )


def draw(w: dict[str, int]) -> Space:
    from math import hypot

    s = Space()
    s.floor((1.0, 1.2), (13.0, 10.0), 0.0, STONE)
    center = (-1.22, -1.23)
    ox, oy = center
    height = 1.64
    s.box((ox, oy, 0.79), (0.58, 0.57, 1.58), BASE, "Steel pivot mount")
    s.cylinder((ox, oy, height), 0.24, 0.16, BASE, "Bearing hub")
    sx, sy = w["sx"], w["sy"]
    norm = hypot(sx, sy)
    nx, ny = sx / norm, sy / norm
    s.beam(
        (ox, oy, height),
        (ox + nx * w["outer"] / 10, oy + ny * w["outer"] / 10, height),
        0.12,
        BASE,
        "Guard arm",
    )
    s.beam(
        (ox + nx * w["inner"] / 10, oy + ny * w["inner"] / 10, height),
        (ox + nx * w["outer"] / 10, oy + ny * w["outer"] / 10, height),
        0.23,
        PALETTE[3],
        "Swept red handle",
    )
    # A square section locates the end stop without drawing the arc over the image.
    for tx, ty in ((ox + nx * 3.5, oy + ny * 3.5), (ox, oy + 3.5)):
        s.box((tx, ty, 0.88), (0.39, 0.43, 1.77), PALETTE[1], "Fixed swing stop")
    s.mark("axis", (ox, oy, height + 0.10), PALETTE[5], 0.087)
    s.mark("begin", (ox + nx * 3.48, oy + ny * 3.48, 1.80), PALETTE[1], 0.094)
    s.mark(
        "inner",
        (ox + nx * w["inner"] / 10, oy + ny * w["inner"] / 10, height + 0.126),
        PALETTE[3],
        0.083,
    )
    s.mark(
        "outer",
        (ox + nx * w["outer"] / 10, oy + ny * w["outer"] / 10, height + 0.127),
        PALETTE[3],
        0.084,
    )
    s.mark("end", (ox, oy + 3.5, 1.80), PALETTE[1], 0.10)
    for i, a in enumerate("ABCD"):
        x = ox + w[f"{a}x"] / 10
        y = oy + w[f"{a}z"] / 10
        z = height + 0.72 * w[f"{a}h"]
        pole_x = 3.08
        s.box((pole_x, y, 1.17), (0.20, 0.20, 2.32), BASE, "Remote knob bracket post")
        s.beam((pole_x, y, z - 0.24), (x, y, z - 0.24), 0.077, TIMBER, "Probe stem")
        s.beam((x, y, z - 0.24), (x, y, z - 0.06), 0.06, BASE, "Vertical knob carrier")
        s.cylinder((x, y, z), 0.116, 0.155, PALETTE[i], "Marked knob")
        s.mark(f"{a}plan", (x, y, z + 0.092), PALETTE[i], 0.085)
        s.beam(
            (x, y - 0.05, z),
            (x, y - 0.05, z + 0.30),
            0.056,
            TIMBER,
            "Eye-level witness carrier",
        )
        s.mark(f"{a}face", (x, y - 0.095, z + 0.30), PALETTE[i], 0.085, face="front")
        s.label(a, (x + 0.23, y, z + 0.10), 0.22)
        s.clutter((pole_x + 0.49, y, 0.31), size=(0.55, 0.51, 0.62))
    s.mark("height", (ox, oy - 0.273, height + 0.30), PALETTE[3], 0.09, face="front")
    s.floor((5.12, 1.34), (3.26, 2.24), 0.30, TIMBER)
    s.beam((4.2, 1.4, 0.61), (6.10, 1.4, 0.61), 0.17, BASE, "Spare handle")
    for x in (4.25, 4.57):
        s.box((x, 1.4, 0.79), (0.13, 0.24, 0.16), PALETTE[6], "Spare double flat")
    s.shot(
        (0.60, 0.60, 15.0),
        (0.60, 0.60, 0.2),
        8.2,
        "axis",
        "begin",
        "inner",
        "outer",
        "end",
        *(f"{a}plan" for a in "ABCD"),
    )
    s.shot(
        (4.2, -14.2, 2.28),
        (0.0, 0.3, 2.28),
        8.7,
        "height",
        *(f"{a}face" for a in "ABCD"),
    )
    s.shot((5.1, -0.27, 7.0), (5.12, 1.34, 0.3), 4.5)
    return s


def decode(e: Record) -> dict[str, int]:
    from math import dist

    handle, side = (e[str(i)] for i in (1, 2))
    plan = handle
    p = point(handle, "axis")
    q = point(handle, "begin")
    output = {
        "sx": 2,
        "sy": int(p[1] - q[1] > 0.26 * (q[0] - p[0])),
        **{
            k: round(10 * dist(p, point(handle, k)) * 8.2 / 1120)
            for k in ("inner", "outer")
        },
    }
    p = point(plan, "axis")
    h = point(side, "height")[1]
    for a in "ABCD":
        q = point(plan, f"{a}plan")
        output.update(
            {
                f"{a}x": round(10 * (q[0] - p[0]) * 8.2 / 1120),
                f"{a}z": round(10 * (p[1] - q[1]) * 8.2 / 1120),
                f"{a}h": int(h - point(side, f"{a}face")[1] > 40),
            }
        )
    return output


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
