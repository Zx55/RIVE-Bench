"""Metric cabinet, drip plate, and open tub surfaces."""

from __future__ import annotations

from math import cos, sin, tau

from .layout import WORLD
from .mesh import Surfaces


def slopes(variant: str) -> tuple[float, float, float]:
    plate = WORLD["plate"]
    gx, gy = plate["grade"]
    center = plate["origin_height"]
    if variant == "reverse_depth":
        return gx, -gy, center + 2 * gy * plate["y"][0]
    if variant == "reverse_width":
        return -gx, gy, center + 2 * gx * plate["x"][1]
    return gx, gy, center


def mouth(
    scene: Surfaces,
    center: tuple[float, float],
    opening: tuple[float, float],
    color: str,
) -> None:
    x, y = center
    a, b = opening[0] / 2, opening[1] / 2
    lip, z = 0.018, 0.246
    colors = [int(color[i : i + 2], 16) for i in (0, 2, 4)]
    lighter = "".join(f"{round(v + (255 - v) * 0.18):02x}" for v in colors)
    darker = "".join(f"{round(v * 0.78):02x}" for v in colors)
    scene.box(x - a - lip, x + a + lip, y - b - lip, y + b + lip, 0.012, 0.029, darker)
    for sx in (-1, 1):
        inner = x + sx * a
        left, right = sorted((inner, inner + sx * lip))
        scene.box(left, right, y - b - lip, y + b + lip, 0.028, z, color)
        scene.box(
            left - 0.003, right + 0.003, y - b - lip, y + b + lip, z, z + 0.009, lighter
        )
    for sy in (-1, 1):
        inner = y + sy * b
        front, back = sorted((inner, inner + sy * lip))
        scene.box(x - a, x + a, front, back, 0.028, z, color)
        scene.box(x - a, x + a, front - 0.003, back + 0.003, z, z + 0.009, lighter)
    for dy in (-0.005, 0.005):
        scene.box(
            x - 0.042,
            x + 0.042,
            y - b - lip + dy - 0.005,
            y - b - lip + dy + 0.005,
            0.179,
            0.196,
            "aba692",
        )


def pitched_block(
    scene: Surfaces,
    lo: tuple[float, float],
    hi: tuple[float, float],
    z_limits: tuple[float, float],
    shape: tuple[float, float, float],
    color: str,
) -> None:
    gx, gy, center = shape
    x0, y0 = lo
    x1, y1 = hi
    scene.solid(
        [
            (x, y, center + gx * x + gy * y + z)
            for z in z_limits
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        ],
        color,
    )


def build(variant: str) -> Surfaces:
    scene = Surfaces()
    scene.section = "Workshop cabinet"
    plate = WORLD["plate"]
    x0, x1 = plate["x"]
    y0, y1 = plate["y"]
    gx, gy, center = slopes(variant)
    mint, dark = "788d7c", "526a5e"
    wood, metal, edge = "9b846b", "aab2b1", "6a7880"
    scene.box(-1.8, 3.5, -1.90, 1.16, -0.13, -0.004, "b9ad9a")
    scene.box(-1.7, 3.5, 0.69, 0.84, 0.0, 1.80, "ddd3bc")
    scene.box(-0.64, 0.64, -0.42, 0.47, -0.004, 0.010, "b6a48a")
    scene.box(-0.55, 0.55, 0.42, 0.45, 0.01, 1.10, wood)
    for x in (-0.555, 0.555):
        for y in (-0.42, 0.417):
            post = "8e9c89" if y < 0 else "566e64"
            scene.box(x - 0.029, x + 0.029, y - 0.025, y + 0.025, 0.009, 1.14, post)
        scene.box(x - 0.030, x + 0.030, -0.42, 0.45, 0.30, 0.331, dark)
        scene.box(x - 0.030, x + 0.030, -0.42, 0.45, 0.523, 0.551, mint)
        scene.box(x - 0.030, x + 0.030, -0.42, 0.45, 0.931, 0.99, mint)
        for y in (-0.25, 0.25):
            scene.box(
                x - 0.028, x + 0.028, y - 0.018, y + 0.018, 0.014, 0.535, "a38c6e"
            )

    for y in (-0.42, 0.42):
        rail = "a08b64" if y < 0 else "5d776a"
        scene.box(-0.59, 0.58, y - 0.020, y + 0.021, 0.316, 0.349, rail)
        if y < 0:
            for x in (-0.43, 0.43):
                scene.cylinder((x, y, 0.355), 0.025, 0.014, "bdab76", sides=14)
        # An upper level crossbar lies close to the photographed plate edge.
        scene.box(-0.589, 0.589, y - 0.017, y + 0.017, 0.545, 0.578, mint)
        scene.box(-0.61, 0.61, y - 0.020, y + 0.011, 0.939, 1.025, mint)

    scene.box(-0.70, 0.70, -0.50, 0.53, 1.025, 1.093, "e2dfd1")
    scene.box(-0.46, 0.43, -0.352, 0.34, 0.938, 1.102, "e6e2d7")
    scene.box(-0.382, 0.365, -0.28, 0.27, 0.890, 0.940, "dbd6c8")
    scene.cylinder((0.06, 0.07, 0.823), 0.044, 0.145, "ada79a")
    scene.tube((0.06, 0.07, 0.787), (0.06, 0.24, 0.777), 0.029, "a59d8b")
    scene.tube((0.06, 0.24, 0.777), (0.06, 0.30, 0.868), 0.029, "a59d8b")

    scene.section = "Drip plate"
    pitched_block(scene, (x0, y0), (x1, y1), (-0.016, 0), (gx, gy, center), metal)
    scene.section = "Cabinet valances and edge stiffeners"
    # Front hem and nearby upper cover occlude different depth grades.
    fixed_front = center + gy * y0
    pitched_block(
        scene,
        (x0, y0 - 0.002),
        (x1, y0 + 0.009),
        (-0.057, 0),
        (gx, 0, fixed_front),
        edge,
    )
    pitched_block(
        scene,
        (x0 - 0.003, y0 - 0.014),
        (x1 + 0.003, y0 - 0.008),
        (-0.004, 0.001),
        (gx, 0, fixed_front),
        "bfc6c5",
    )
    pitched_block(
        scene,
        (x0 - 0.014, y0 - 0.027),
        (x1 + 0.014, y0 - 0.017),
        (0.001, 0.087),
        (gx, 0, fixed_front),
        "b8ae9b",
    )
    # The side aperture similarly screens the far width grade.
    fixed_side = center + gx * x1
    pitched_block(
        scene,
        (x1 + 0.026, y0 - 0.003),
        (x1 + 0.032, y1 + 0.003),
        (-0.128, -0.005),
        (0, gy, fixed_side),
        metal,
    )
    pitched_block(
        scene,
        (x1 + 0.026, y0 - 0.003),
        (x1 + 0.032, y1 + 0.003),
        (-0.006, 0.004),
        (0, gy, fixed_side),
        "c5cecc",
    )
    side_screen = [
        (x, y, fixed_side + gy * y + 0.004 if zb else 0.907)
        for zb in (True, False)
        for x, y in (
            (x1 + 0.036, y0 - 0.029),
            (x1 + 0.047, y0 - 0.029),
            (x1 + 0.047, y1 + 0.021),
            (x1 + 0.036, y1 + 0.021),
        )
    ]
    scene.solid(side_screen, "b8ae9b")
    for y in (-0.223, 0.223):
        z = fixed_side + gy * y
        scene.box(
            x1 - 0.016, x1 + 0.028, y - 0.012, y + 0.012, z - 0.014, z - 0.002, "a1ada9"
        )

    for a, b in ((-0.405, -0.345), (0.351, 0.43)):
        scene.box(a, b, -0.336, -0.310, 0.414, 0.82, "a49073")
    for a, b in ((-0.308, -0.250), (0.248, 0.289)):
        scene.box(0.430, 0.441, a, b, 0.432, 0.858, "a49073")

    scene.section = "Plate support posts"
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        scene.tube(
            (x, y, 0.011), (x, y, center + gx * x + gy * y - 0.015), 0.013, "9b9f98"
        )

    def color_at(name: str) -> str:
        swap = {"green": "blue", "blue": "green"} if variant == "swap_tubs" else {}
        return WORLD["tubs"][swap.get(name, name)]["color"]

    scene.section = "Open tubs"
    for name, tub in WORLD["tubs"].items():
        mouth(scene, tub["center"], tub["opening"], color_at(name))

    scene.section = "Adjacent worktop and spare pan"
    scene.box(1.84, 3.30, -0.27, 0.57, 0.759, 0.798, "a58c6b")
    scene.box(1.84, 1.90, -0.28, 0.60, 0.798, 1.48, "c8bba8")
    scene.box(1.86, 3.26, 0.50, 0.56, 0.0, 0.76, mint)
    scene.box(1.86, 1.93, -0.25, 0.56, 0.01, 0.76, mint)
    scene.box(3.22, 3.28, -0.25, 0.56, 0.01, 0.76, mint)
    for x in (2.15, 2.85):
        scene.box(x - 0.06, x + 0.06, 0.02, 0.26, 0.795, 0.817, "878374")
    sx, sy, sh = -0.15, -0.08, 1.217
    pitched_block(
        scene, (2.24, 0.018), (3.02, 0.445), (-0.020, 0), (sx, sy, sh), "a3acac"
    )
    pitched_block(
        scene, (2.24, 0.012), (3.02, 0.017), (-0.023, 0.024), (sx, sy, sh), "758387"
    )
    for x, y in ((2.26, 0.044), (3.00, 0.433)):
        scene.cylinder((x, y, sh + sx * x + sy * y - 0.004), 0.029, 0.026, "909998")
    scene.cylinder((2.96, 0.446, 0.899), 0.057, 0.206, "a57354", rim_radius=0.065)
    scene.section = "Registration handles and cabinet stiles"
    for x in (-0.561, 0.561):
        scene.box(x - 0.033, x + 0.033, -0.397, -0.321, 0.300, 0.323, "934d31")
        scene.cylinder((x, -0.360, 0.318), 0.033, 0.026, "934d31")
        orange_knob(scene, x, -0.360, 0.355)
        scene.box(x - 0.042, x + 0.042, 0.335, 0.401, 0.330, 0.393, "304e50")
        scene.box(x - 0.032, x + 0.032, 0.346, 0.390, 0.391, 0.398, "486268")
    return scene


def orange_knob(scene: Surfaces, x: float, y: float, z: float) -> None:
    profile = (
        (-0.036, 0.019),
        (-0.033, 0.030),
        (-0.024, 0.041),
        (-0.011, 0.047),
        (0.005, 0.050),
        (0.020, 0.047),
        (0.033, 0.037),
        (0.040, 0.025),
        (0.045, 0.010),
    )
    rings = [
        [
            (x + r * cos(tau * i / 32), y + r * sin(tau * i / 32), z + h)
            for i in range(32)
        ]
        for h, r in profile
    ]
    scene.face(rings[0][::-1], "b44522")
    scene.face(rings[-1], "b44522")
    for lo, hi in zip(rings, rings[1:]):
        for i in range(32):
            j = (i + 1) % 32
            scene.face([lo[i], lo[j], hi[j], hi[i]], "c54e29")
