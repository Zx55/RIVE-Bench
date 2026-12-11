"""Installed and prepared physical screens and their shared rack frame."""

from math import cos, sin, tau

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import WORLD, eye, slots
from .mesh import Point, Surfaces


def leaf(
    s: Surfaces, name: str, state: Record, shelf: float, laid_x: float | None = None
) -> None:
    s.section = (
        f"{name} prepared panel" if laid_x is not None else f"{name} installed screen"
    )
    r = WORLD["screens"][name]
    left, right, bottom, top = r["outer"]
    win0, win1 = WORLD["slot_heights"]
    cuts = slots(name, state)
    xs = sorted({left, right, *(u for slot in cuts for u in slot)})
    zs = sorted({bottom, win0, win1, top})
    half = WORLD["thickness"] / 2

    def part(
        x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, tint: str
    ) -> None:
        if laid_x is None:
            s.box(x0, x1, y0 + shelf, y1 + shelf, z0, z1, tint)
        else:
            s.box(
                x0 + laid_x,
                x1 + laid_x,
                z0 + 1.595,
                z1 + 1.595,
                shelf - y1,
                shelf - y0,
                tint,
            )

    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            x, z = (x0 + x1) / 2, (z0 + z1) / 2
            if win0 < z < win1 and any(a < x < b for a, b in cuts):
                continue
            part(x0, x1, -half, half, z0, z1, r["color"])
    part(
        left + 0.010,
        right - 0.010,
        -half - 0.004,
        half + 0.004,
        top - 0.026,
        top,
        "a49b7e",
    )
    part(
        left + 0.010,
        right - 0.010,
        -half - 0.004,
        half + 0.004,
        bottom,
        bottom + 0.026,
        "988e72",
    )
    for v in WORLD["datum_studs_x"]:
        if laid_x is None:
            s.tube(
                (v, shelf - 0.015, top - 0.052),
                (v, shelf - 0.025, top - 0.052),
                0.018,
                "b19965",
                sides=18,
            )
        else:
            s.cylinder(
                (laid_x + v, top - 0.052 + 1.595, shelf + 0.012),
                0.018,
                0.012,
                "b19965",
                sides=18,
            )


def guide(s: Surfaces, ex: float, ey: float) -> None:
    z = WORLD["view_height"]
    for p in [(ex, ey, 0.033), (ex, ey, 0.549)]:
        s.cylinder(
            p,
            0.069 if p[2] < 0.04 else 0.026,
            0.060 if p[2] < 0.04 else 1.027,
            "967c56",
            sides=24,
        )
    outline = 0.066
    hole = 0.034

    def pt(radius: float, t: float, offset: float) -> Point:
        return (
            ex + radius * cos(t),
            ey + 0.669 * radius * sin(t) + 0.743 * offset,
            z + 0.743 * radius * sin(t) - 0.669 * offset,
        )

    for i in range(36):
        a, b = tau * i / 36, tau * (i + 1) / 36
        for dy in (-0.010, 0.010):
            s.face(
                [
                    pt(rad, t, dy)
                    for rad, t in ((hole, a), (outline, a), (outline, b), (hole, b))
                ],
                "b39255",
            )
        s.face(
            [
                pt(outline, t, dy)
                for t, dy in ((a, -0.010), (a, 0.010), (b, 0.010), (b, -0.010))
            ],
            "bc9c62",
        )
        s.face(
            [
                pt(hole, t, dy)
                for t, dy in ((a, -0.010), (a, 0.010), (b, 0.010), (b, -0.010))
            ],
            "92794f",
        )


def marks(s: Surfaces) -> None:
    y, z = WORLD["back_y"], WORLD["view_height"]
    s.box(-0.918, 0.918, y + 0.019, y + 0.079, 0.711, 1.435, "a39a81")
    s.box(-0.946, 0.943, y + 0.060, y + 0.105, 0.73, 1.44, "b5ab91")
    for label, row in WORLD["dots"].items():
        s.section = f"Back-board dot {label}"
        x = row["x"]
        c = row["color"]
        s.cylinder((x, y, z - 0.052), 0.034, 0.015, c, sides=20)
        s.tube((x, y, z - 0.062), (x, y, z), 0.008, "8b7e65", sides=12)
        s.cylinder((x, y, z), WORLD["dot_radius"], 0.034, c, sides=24)
        s.cylinder((x, y, z + 0.017), WORLD["dot_radius"] - 0.002, 0.004, c, sides=24)


def frame(s: Surfaces, shift: float = 0) -> None:
    default = "Pale queried rack" if shift == 0 else "Dark neighboring rack"
    s.section = default
    for x in (-0.873, 0.874):
        s.box(
            x + shift - 0.039, x + shift + 0.039, -0.238, 1.390, 0.70, 0.823, "ae9d7e"
        )
        s.box(
            x + shift - 0.044,
            x + shift + 0.044,
            -0.178,
            -0.118,
            0.70,
            1.78,
            "bbae93" if shift == 0 else "77796b",
        )
        s.box(x + shift - 0.041, x + shift + 0.041, 1.30, 1.39, 0.70, 1.78, "a99b81")
        s.section = default + " front stop"
        tint = "ddd0b3" if shift == 0 else "73776e"
        s.box(x + shift - 0.039, x + shift + 0.039, -0.214, -0.163, 1.651, 1.705, tint)
        s.cylinder((x + shift, -0.192, 1.709), 0.016, 0.007, "857b65", sides=18)
        s.tube(
            (x + shift, -0.219, 1.677),
            (x + shift, -0.209, 1.677),
            0.014,
            "827664",
            sides=16,
        )
        s.section = default
    s.box(-0.92 + shift, 0.92 + shift, -0.174, -0.112, 0.672, 0.748, "a5977a")
    s.box(-0.93 + shift, 0.928 + shift, -0.17, 1.394, 0.638, 0.682, "8a8070")
    for y in WORLD["rail_y"]:
        for dy in (-0.019, 0.019):
            s.box(
                -0.802 + shift,
                0.813 + shift,
                y + dy - 0.006,
                y + dy + 0.006,
                0.681,
                0.714,
                "8b8c7d",
            )
        for x in WORLD["datum_studs_x"]:
            s.cylinder((shift + x, y - 0.037, 0.727), 0.019, 0.027, "ac9261", sides=16)
    s.box(
        -0.905 + shift,
        0.908 + shift,
        -0.156,
        -0.115,
        1.739,
        1.785,
        "b8ad91" if shift == 0 else "74776c",
    )


def room(s: Surfaces) -> None:
    s.box(-3.63, 3.64, -2.127, 3.50, -0.12, -0.010, "a29581")
    for i in range(32):
        x = -3.61 + 0.226 * i
        s.box(
            x,
            x + 0.221,
            -2.11,
            3.48,
            -0.016,
            0.001,
            ("b1a48e", "b8aa91", "a99a86", "b5a892")[i % 4],
        )
    s.box(-3.63, 3.64, 3.42, 3.59, 0, 2.75, "d9d1ba")
    s.box(-3.64, -3.51, -2.12, 3.49, 0, 2.77, "d7cdb8")
    s.box(3.51, 3.64, -2.12, 3.49, 0, 2.77, "d8d1bd")
    s.box(-3.0, 3.0, 2.15, 3.36, 0.752, 0.814, "d6c6a4")
    for x in (-2.875, 0.0, 2.876):
        s.box(x - 0.048, x + 0.048, 2.28, 3.28, 0, 0.760, "9b8c73")
    for i in range(3):
        s.box(-2.82, 2.81, 3.03 + i * 0.077, 3.081 + i * 0.077, 0.817, 0.824, "c6b492")
    s.cylinder((-2.98, 2.06, 0.889), 0.080, 0.155, "a08c70", sides=20)
    s.cylinder((3.07, 2.31, 0.892), 0.079, 0.161, "938778", sides=20)


def build(state: Record, pose: str) -> Surfaces:
    s = Surfaces()
    s.section = "Craft room and preparation workbench"
    room(s)
    s.section = "Tilted brass eye guide"
    guide(s, *eye(state))
    s.section = "Backboard and marker stands"
    marks(s)
    frame(s)
    if pose == "installed":
        for i, name in enumerate(state["order"]):
            leaf(s, name, state, WORLD["rail_y"][i])
    else:
        for x, name in zip((-1.69, 0.0, 1.63), WORLD["screens"], strict=True):
            leaf(s, name, state, 0.835, x)
    spare_x = 2.48
    frame(s, spare_x)
    # The neighboring fixture always carries the blue leaf in front of red.
    for i, name in enumerate(("blue", "red", "green")):
        s.section = f"{name} spare screen"
        r = WORLD["screens"][name]
        left, right, bottom, top = r["outer"]
        s.box(
            left + spare_x,
            right + spare_x,
            WORLD["rail_y"][i] - 0.010,
            WORLD["rail_y"][i] + 0.010,
            bottom,
            top,
            r["color"],
        )
        s.box(
            left + spare_x + 0.013,
            right + spare_x - 0.013,
            WORLD["rail_y"][i] - 0.013,
            WORLD["rail_y"][i] + 0.013,
            top - 0.024,
            top,
            "908872",
        )
    return s
