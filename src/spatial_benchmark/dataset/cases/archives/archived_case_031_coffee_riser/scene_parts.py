"""Named fixture and evidence meshes for the coffee counter."""

from math import cos, sin, tau

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import GEOMETRY, OPTIONS_FINISH, WORLD, cutout, mark_centers, tipped
from .mesh import Surfaces


def ring(
    s: Surfaces, x: float, y: float, z: float, radius: float, variant: int
) -> None:
    for i in range(48):
        a, b = tau * i / 48, tau * (i + 1) / 48
        ri = radius - 0.012 + 0.003 * sin(4 * a + variant)
        ro = radius + 0.002 * cos(5 * a + variant)
        s.face(
            [
                (x + ri * cos(a), y + ri * sin(a), z),
                (x + ro * cos(a), y + ro * sin(a), z),
                (x + ro * cos(b), y + ro * sin(b), z),
                (x + ri * cos(b), y + ri * sin(b), z),
            ],
            ("948d7b", "a49882", "a09580", "b0a28d")[(i * 3 + variant) % 4],
        )


def ghost(s: Surfaces, center: list[float], angle: int, spare: bool = False) -> None:
    x, y = center
    s.box(
        x - 0.588,
        x + 0.588,
        y - 0.319,
        y + 0.319,
        0.9621,
        0.963,
        "d6cebc" if spare else "e3dbc6",
    )
    ring_r = GEOMETRY["foot_radius"]
    for i, (u, v) in enumerate(mark_centers(center, angle)):
        ring(s, u, v, 0.9638, ring_r, i)
        ring(s, u + 0.004, v - 0.002, 0.9640, ring_r - 0.013, 13 + i)


def stand_box(
    s: Surfaces,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    color: str,
) -> None:
    s.solid(
        [
            tipped(x, y, z)
            for z in (z0, z1)
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        ],
        color,
    )


def riser(s: Surfaces, turn_cutout: int) -> None:
    a, b, c, d = GEOMETRY["outer"]
    x0, x1, y0, y1 = cutout(turn_cutout)
    sections = [(a, x0, c, d), (x1, b, c, d), (x0, x1, c, y0), (x0, x1, y1, d)]
    for z0, z1, color in ((-0.103, -0.077, "697779"), (0.075, 0.101, "91a2a0")):
        for g, h, i, j in sections:
            stand_box(s, g, h, i, j, z0, z1, color)
    for x in (a, b - 0.025):
        stand_box(s, x, x + 0.025, c, d, -0.077, 0.075, "7d8e89")
    for y in (c, d - 0.025):
        stand_box(s, a, b, y, y + 0.025, -0.077, 0.075, "83918b")
    for y in (y0 - 0.012, y1):
        stand_box(s, x0, x1, y, y + 0.012, -0.077, 0.075, "454e4f")
    for x in (x0 - 0.012, x1):
        stand_box(s, x, x + 0.012, y0, y1, -0.077, 0.075, "414a4c")

    # Foot pads face the camera while the opposite edge rests on the worktop.
    s.section = "Rubber feet"
    for u, v in GEOMETRY["feet"]:
        near, far = tipped(u, v, -0.104), tipped(u, v, -0.157)
        s.tube(near, far, GEOMETRY["foot_radius"] - 0.004, "3f4a48", sides=28)
        s.tube(tipped(u, v, -0.145), tipped(u, v, -0.158), 0.021, "5f6460", sides=20)
        for du in (-0.043, 0.043):
            s.tube(
                tipped(u + du, v + 0.052, -0.105),
                tipped(u + du, v + 0.052, -0.120),
                0.006,
                "a3a49a",
                sides=12,
            )

    s.section = "Tipped coffee riser and opening"
    stand_box(s, a + 0.026, b - 0.028, c + 0.013, c + 0.037, -0.108, -0.099, "baa27b")
    for n in range(14):
        x = a + 0.054 + n * 0.081
        s.tube(
            tipped(x, c + 0.026, -0.108),
            tipped(x, c + 0.026, -0.114),
            0.004,
            "514d44",
            sides=10,
        )


def cupboard(s: Surfaces, low: float, high: float) -> None:
    s.box(low, high, -0.675, 0.607, 0.889, 0.962, "c6bda6")
    s.box(low + 0.018, high - 0.018, -0.625, 0.53, 0.075, 0.891, "929b82")
    for i in range(3):
        x0 = low + (high - low) * i / 3 + 0.015
        x1 = low + (high - low) * (i + 1) / 3 - 0.015
        s.box(x0, x1, -0.653, -0.614, 0.163, 0.825, "8e9781")
        s.box(x0 + 0.051, x1 - 0.054, -0.660, -0.648, 0.233, 0.743, "89947d")
        s.tube(
            (x0 + 0.082, -0.678, 0.711),
            (x0 + 0.208, -0.678, 0.711),
            0.012,
            "a99774",
            sides=16,
        )


def build(state: Record) -> Surfaces:
    s = Surfaces()
    s.section = "Coffee room and fitted cupboards"
    s.box(-2.14, 3.21, -2.53, 0.78, -0.15, 0.0, "ac9c87")
    for i in range(13):
        a = -2.13 + i * 0.417
        for j in range(9):
            b = -2.53 + j * 0.358
            s.box(
                a,
                a + 0.411,
                b,
                b + 0.353,
                -0.019,
                0.002,
                ("baaa93", "beae97", "b3a38e", "c1b199")[i % 4],
            )
    s.box(-2.15, 3.24, 0.609, 0.75, 0.0, 2.55, "e5dfcd")
    for i in range(24):
        a = -2.13 + i * 0.223
        s.box(
            a,
            a + 0.198,
            0.584,
            0.605,
            0.963,
            1.567,
            ("dbd0bb", "ddd3bf", "d8ceb9", "e4d9c5")[i % 4],
        )
    s.box(-2.13, 3.22, 0.570, 0.607, 0.963, 1.023, "b3ab98")
    cupboard(s, -2.13, 0.664)
    cupboard(s, 1.495, 3.22)
    for x0, x1, y0, y1 in (
        (0.664, 1.495, -0.675, -0.445),
        (0.664, 1.495, 0.413, 0.607),
    ):
        s.box(x0, x1, y0, y1, 0.891, 0.961, "c6bda6")
    s.section = "Sink bowl and plumbing"
    s.box(0.68, 1.48, -0.445, 0.413, 0.688, 0.710, "8d9b98")
    for x0, x1 in ((0.665, 0.702), (1.461, 1.495)):
        s.box(x0, x1, -0.445, 0.413, 0.707, 0.966, "9ca5a1")
    for y0, y1 in ((-0.446, -0.409), (0.379, 0.414)):
        s.box(0.696, 1.469, y0, y1, 0.708, 0.968, "a1aaa6")
    for x0, x1 in ((0.649, 0.701), (1.462, 1.510)):
        s.box(x0, x1, -0.462, 0.433, 0.964, 0.981, "c2c7c0")
    for y0, y1 in ((-0.463, -0.406), (0.379, 0.435)):
        s.box(0.668, 1.486, y0, y1, 0.967, 0.984, "c0c5bd")
    s.tube((1.077, 0.455, 0.961), (1.077, 0.455, 1.242), 0.029, "a3aba5", sides=20)
    s.tube((1.077, 0.455, 1.242), (1.077, 0.158, 1.251), 0.025, "acb5af", sides=20)
    s.tube((1.077, 0.158, 1.250), (1.077, 0.158, 1.198), 0.025, "9da9a2", sides=20)
    s.cylinder((1.083, -0.017, 0.713), 0.074, 0.008, "adb4ac", sides=30)
    s.cylinder((1.083, -0.017, 0.722), 0.045, 0.011, "8d9c96", sides=20)

    center = WORLD["seat_center"]
    s.section = "Sink-side old foot impressions"
    ghost(s, center, state["imprint_degrees"])
    for name, cap in WORLD["caps"].items():
        s.section = f"Flush service cap {name}"
        x, y = center[0] + cap["center"][0], center[1] + cap["center"][1]
        r = cap["radius"]
        finish = OPTIONS_FINISH[cap["color"]]
        s.cylinder((x, y, 0.963), r + 0.008, 0.012, "8c897b", sides=40)
        s.cylinder((x, y, 0.971), r, 0.009, finish, sides=40)
        s.tube(
            (x - r * 0.47, y, 0.976), (x + r * 0.44, y, 0.976), 0.003, "aca38d", sides=8
        )

    old = WORLD["nearby_fixture"]
    s.section = "Neighboring appliance marks"
    ghost(s, old["center"], old["degrees"], True)
    s.section = "Tipped coffee riser and opening"
    riser(s, state["panel_degrees"])

    s.section = "Ceramics, tea towel and tin"
    # Cabinets, ceramic mugs, a tin, and a folded tea towel.
    for x, y, shade in (
        (-0.48, 0.430, "9c775b"),
        (-0.24, 0.411, "d4c4a6"),
        (2.86, 0.438, "b17761"),
    ):
        s.cylinder((x, y, 1.015), 0.063, 0.104, shade, sides=28)
        s.cylinder((x, y, 1.068), 0.049, 0.008, "786f5d", sides=28)
        s.tube((x + 0.059, y, 1.039), (x + 0.093, y, 1.033), 0.012, shade, sides=12)
        s.tube((x + 0.093, y, 1.035), (x + 0.090, y, 0.995), 0.012, shade, sides=12)
        s.tube((x + 0.089, y, 0.995), (x + 0.059, y, 0.994), 0.010, shade, sides=12)
    s.box(0.178, 0.414, 0.363, 0.534, 0.964, 0.983, "b8a881")
    s.box(0.193, 0.405, 0.378, 0.524, 0.984, 1.008, "c4b292")
    for i in range(13):
        y = 0.379 + 0.0106 * i
        s.box(0.204, 0.403, y, y + 0.002, 1.008, 1.010, "b5a486")
    s.cylinder((2.96, -0.436, 1.071), 0.081, 0.217, "b5986d", sides=32)
    s.cylinder((2.96, -0.436, 1.184), 0.083, 0.011, "a49780", sides=32)
    return s
