"""Closed bead drives on independent sample fabric shafts."""

from math import cos, pi, sin, tau

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import WORLD, code, winding
from .mesh import Surfaces

STRIPES = ("c79469", "e0c091", "c08358", "ebd0a2")


def bead(s: Surfaces, x: float, y: float, z: float, tint: str) -> None:
    for band in (-1, 0, 1):
        s.cylinder(
            (x, y, z + band * 0.005),
            0.013 if band == 0 else 0.011,
            0.0054,
            tint,
            sides=10,
        )


def crimps(s: Surfaces, y: float, z: float, pattern: str) -> None:
    x = WORLD["drive_x"]
    brass = "b38d51"
    if pattern == "paired":
        for dz in (-0.038, 0.038):
            s.cylinder((x, y, z + dz), 0.025, 0.049, brass, sides=20)
            s.cylinder((x, y, z + dz - 0.023), 0.026, 0.008, "c39c60", sides=18)
            s.cylinder((x, y, z + dz + 0.023), 0.026, 0.008, "c39c60", sides=18)
    else:
        s.cylinder((x, y, z), 0.025, 0.126, brass, sides=20)
        for dz in (-0.061, 0.061):
            s.cylinder((x, y, z + dz), 0.026, 0.008, "c39c60", sides=18)


def loop(s: Surfaces, name: str, state: Record) -> None:
    s.section = f"{name} drive drum"
    r = WORLD["drive_radius"]
    x = WORLD["drive_x"]
    a, h = (WORLD["rollers"][name][key] for key in ("y", "z"))
    bottom = WORLD["lower_axle"]
    s.cylinder((x - 0.025, a, h), r - 0.012, 0.080, "766a57", "x", sides=32)
    s.cylinder((x + 0.025, a, h), r - 0.004, 0.032, "514d44", "x", sides=40)
    s.cylinder((x + 0.047, a, h), r - 0.017, 0.019, "817260", "x", sides=36)
    s.cylinder((x + 0.070, a, h), 0.034, 0.028, "a7977c", "x", sides=20)
    for i in range(16):
        t = tau * i / 16
        s.cylinder(
            (x + 0.074, a + 0.072 * cos(t), h + 0.072 * sin(t)),
            0.007,
            0.007,
            "917d63",
            "x",
            sides=10,
        )

    s.section = f"{name} closed loop"
    for side in (-1, 1):
        y = a + side * r
        s.tube((x, y, bottom), (x, y, h), 0.0036, "92816e", sides=6)
        for index in range(int((h - bottom - 0.013) / 0.028) + 1):
            bead(s, x, y, bottom + 0.013 + index * 0.028, "a69c86")
    for height, start in ((h, 0.0), (bottom, pi)):
        pts = [
            (x, a + r * cos(start + pi * i / 14), height + r * sin(start + pi * i / 14))
            for i in range(15)
        ]
        for j, p in enumerate(pts):
            bead(s, *p, "a69c86")
            if j:
                s.tube(pts[j - 1], p, 0.0038, "92816e", sides=6)
    s.section = f"{name} sleeve pattern"
    for z in (WORLD["lower_crimp_z"], WORLD["upper_crimp_z"]):
        crimps(s, a - r, z, code(name, state))
    if name == "plain":
        s.section = "Plain return repair sleeve"
        s.cylinder((x, a + r, 1.320), 0.024, 0.044, "b38d51", sides=20)
        s.cylinder((x, a + r, 1.342), 0.025, 0.008, "bc9c63", sides=20)

    if name == state["marked"]:
        s.section = "Wooden pull grip"
        y = a - r
        z = WORLD["grip_z"]
        s.box(
            x - 0.029, x + 0.030, y - 0.053, y + 0.053, z - 0.075, z + 0.075, "9f6740"
        )
        s.box(
            x + 0.025, x + 0.048, y - 0.044, y + 0.043, z - 0.068, z + 0.068, "b88353"
        )
        s.cylinder((x + 0.044, y, z - 0.042), 0.010, 0.011, "795439", "x", sides=13)
        s.cylinder((x + 0.044, y, z + 0.042), 0.010, 0.011, "795439", "x", sides=13)
        s.box(
            x + 0.049, x + 0.050, y - 0.042, y + 0.041, z - 0.048, z - 0.022, "ad5750"
        )


def shade(s: Surfaces, name: str, state: Record) -> None:
    s.section = f"{name} fabric and spindle"
    y, z = (WORLD["rollers"][name][key] for key in ("y", "z"))
    x0, x1 = WORLD["roller_x"]
    inboard = (x0 + x1) / 2
    r = WORLD["fabric_radius"]
    direction = winding(name, state)
    t = y + direction * r
    hem = z - (0.77 if name == "striped" else 0.68)
    primary = "c78e61" if name == "striped" else "7e9b95"
    seal = "b99670" if name == "striped" else "6b8581"
    spindle = (x1 + 0.718) / 2
    s.cylinder((inboard, y, z), r, x1 - x0, primary, "x", sides=36)
    s.cylinder((spindle, y, z), 0.049, 0.718 - x1, "b2a18a", "x", sides=28)
    s.cylinder((x1 + 0.033, y, z), 0.069, 0.039, "917b64", "x", sides=24)
    if name == "striped":
        for i in range(13):
            x = x0 + i * (x1 - x0) / 13
            s.box(
                x,
                x + (x1 - x0) / 13,
                t - 0.006,
                t + 0.006,
                hem + 0.022,
                z,
                STRIPES[i % 4],
            )
        for j in range(7):
            lo = hem + 0.024 + j * (z - hem - 0.024) / 7
            hi = hem + 0.024 + (j + 1) * (z - hem - 0.024) / 7
            s.box(x1 - 0.035, x1 + 0.001, t - 0.008, t + 0.008, lo, hi, STRIPES[j % 4])
    else:
        s.box(x0, x1, t - 0.007, t + 0.007, hem + 0.022, z, primary)
    s.tube((x0 - 0.016, t, hem), (x1 + 0.013, t, hem), 0.020, seal, sides=18)
    s.cylinder(
        (x1 + 0.012, t, hem),
        0.021,
        0.029,
        "8e795d" if name == "striped" else "667971",
        "x",
        sides=18,
    )


def swatch(s: Surfaces, name: str) -> None:
    s.section = f"{name} matching cloth swatch"
    y, z = (WORLD["rollers"][name][key] for key in ("y", "z"))
    lo, hi = y + 0.145, y + 0.265
    s.box(0.657, 0.707, lo - 0.016, hi + 0.016, z + 0.014, z + 0.134, "a3947c")
    for j in range(6):
        y0 = lo + j * (hi - lo) / 6
        y1 = lo + (j + 1) * (hi - lo) / 6
        s.box(
            0.704,
            0.718,
            y0,
            y1,
            z + 0.028,
            z + 0.121,
            STRIPES[j % 4] if name == "striped" else "7e9b95",
        )
    for az in (0.035, 0.116):
        s.cylinder(
            (0.721, (lo + hi) * 0.5, z + az), 0.009, 0.010, "877961", "x", sides=12
        )


def cover(s: Surfaces) -> None:
    plate = WORLD["box"]
    holes = [
        (spec["y"] - 0.052, spec["y"] + 0.052, spec["z"] - 0.052, spec["z"] + 0.052)
        for spec in WORLD["rollers"].values()
    ]
    ys = sorted({-0.904, 0.848, *(p for a, b, _, _ in holes for p in (a, b))})
    zs = sorted({0.674, 2.70, *(p for _, _, c, d in holes for p in (c, d))})
    for y0, y1 in zip(ys, ys[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            y, z = (y0 + y1) / 2, (z0 + z1) / 2
            if any(a < y < b and c < z < d for a, b, c, d in holes):
                continue
            s.box(plate["front_x"], plate["back_x"], y0, y1, z0, z1, "c5b394")


def build(state: Record) -> Surfaces:
    s = Surfaces()
    s.section = "Enclosed awning shop"
    s.box(-1.49, 1.52, -1.50, 1.53, -0.16, 0.0, "9e927b")
    s.box(-1.49, -1.35, -1.52, 1.54, 0, 2.98, "d9cbb0")
    s.box(-1.50, 1.54, -1.53, -1.42, 0, 2.98, "d9ccb1")
    s.box(-1.49, 1.51, 1.42, 1.52, 0, 2.98, "d0c4aa")
    for i in range(21):
        y = -1.42 + 0.139 * i
        s.box(-1.352, -1.347, y, y + 0.003, 0.06, 2.84, "bdb09a")
    s.box(-1.346, -1.333, -1.413, 1.417, 0.822, 0.903, "b1a086")
    s.box(-1.35, -0.93, -1.317, -0.874, 0.847, 0.902, "a28c66")
    s.box(-1.346, -0.95, 0.945, 1.31, 0.847, 0.902, "a5926f")
    s.cylinder((-1.18, -1.13, 0.985), 0.079, 0.173, "b4986d", sides=22)
    s.cylinder((-1.15, 1.15, 0.975), 0.071, 0.145, "a58a67", sides=20)

    # The service cover isolates the photographed cloth ends and the bead drive.
    s.section = "Service cover and axle bores"
    cover(s)
    s.box(0.652, 0.687, -0.916, 0.862, 1.485, 1.531, "a58d6b")
    s.box(0.649, 0.677, -0.909, 0.855, 2.675, 2.721, "a19071")
    s.box(0.655, 0.690, -0.919, -0.884, 1.487, 2.721, "b29e79")
    s.box(0.655, 0.691, 0.832, 0.862, 1.487, 2.721, "b29e79")
    for y in (-0.73, 0, 0.66):
        s.cylinder((0.687, y, 1.513), 0.009, 0.007, "7d6a54", "x", sides=14)
    s.section = "Plain return guide"
    s.box(0.657, 0.690, 0.496, 0.563, 1.224, 1.405, "6d8880")
    s.box(0.659, 0.692, 0.495, 0.564, 1.341, 1.373, "87a097")

    for name in WORLD["rollers"]:
        shade(s, name, state)
        loop(s, name, state)
        swatch(s, name)
    return s
