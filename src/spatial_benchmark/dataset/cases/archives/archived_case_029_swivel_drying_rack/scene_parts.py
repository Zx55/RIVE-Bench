"""Approved laundry fixtures and their mesh groups."""

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import PIVOT, WORLD, local, turn
from .mesh import Point, Surfaces

STRUCTURE = {"upper": "557b83", "lower": "a88158"}
METAL = {"upper": "7d9596", "lower": "b29975"}


def line(s: Surfaces, a: Point, b: Point, radius: float, color: str) -> None:
    s.tube(a, b, radius, color, sides=10)


def rack(s: Surfaces, arm: str, phase: str) -> None:
    z = WORLD["rack_height"][arm]
    rotation = turn(arm, phase)

    def p(u: float, v: float, dz: float = 0) -> Point:
        return local(u, v, z + dz, rotation)

    frame = STRUCTURE[arm]
    finish = METAL[arm]
    s.cylinder((PIVOT[0], PIVOT[1], z), 0.055, 0.069, frame, sides=24)
    line(s, p(0, 0.023), p(0, 0.173), 0.034, frame)
    line(s, p(0, 0.135), p(-0.372, 0.24), 0.021, frame)
    line(s, p(0, 0.135), p(0.372, 0.24), 0.021, frame)
    for u in (-0.372, 0.372):
        line(s, p(u, 0.24), p(u, 1.025), 0.018, frame)
        line(s, p(u, 0.33, 0.015), p(u, 0.47, 0.015), 0.010, finish)
    for v in (0.255, 0.35, 0.45, 0.555, 0.643, 0.915, 1.022):
        line(
            s,
            p(-0.372, v),
            p(0.372, v),
            0.016 if v == 1.022 else 0.007,
            frame if v == 1.022 else finish,
        )
    for u in (-0.21, 0.21):
        line(s, p(u, 0.643), p(u, 0.675), 0.008, "767a6e")
    tip = WORLD["park_fixtures"]
    s.tube(
        p(0, 1.014),
        p(0, tip["tongue_radial_end"]),
        tip["tongue_radius"],
        frame,
        sides=12,
    )


def fitted_peg(s: Surfaces, state: Record, phase: str) -> tuple[float, float]:
    arm = state["owner"]
    u, v = state["socket"]
    level = WORLD["rack_height"][arm]
    rotation = turn(arm, phase)
    base = local(u, v - 0.043, level, rotation)
    elbow = local(u, v, level + 0.057, rotation)
    top = local(u, v, level + 0.089, rotation)
    line(s, base, elbow, 0.007, "776d58")
    line(s, elbow, top, 0.007, "776d58")
    s.cylinder(top, 0.039, 0.041, "cb6a50", rim_radius=0.032, sides=30)
    s.cylinder((top[0], top[1], top[2] + 0.022), 0.022, 0.007, "dd795c", sides=24)
    s.cylinder((top[0], top[1], top[2] + 0.026), 0.007, 0.004, "805542", sides=14)
    return top[0], top[1]


def stop(s: Surfaces, direction: int, arm: str) -> None:
    z = WORLD["rack_height"][arm]
    fixture = WORLD["park_fixtures"]
    x = direction * fixture["receiver_abs_x"]
    frame = STRUCTURE[arm]
    face_y = fixture["stop_face_y"]
    s.box(x - 0.049, x + 0.049, -0.035, -0.008, z - 0.086, z + 0.086, frame)
    s.box(x - 0.046, x + 0.046, -0.340, -0.034, z - 0.078, z - 0.038, frame)
    s.box(x - 0.049, x + 0.049, -0.540, -0.326, z - 0.087, z - 0.030, frame)
    s.box(x - 0.043, x + 0.043, -0.540, -0.493, z - 0.060, z - 0.016, frame)
    s.box(x - 0.044, x + 0.044, face_y, -0.391, z - 0.048, z + 0.061, frame)
    for dx in (-0.029, 0.029):
        s.cylinder((x + dx, -0.416, z + 0.060), 0.008, 0.006, METAL[arm], sides=12)


def build(state_name: str, phase: str) -> Surfaces:
    s = Surfaces()
    s.section = "Enclosed laundry room and grout"
    state = WORLD["worlds"][state_name]
    s.box(-1.76, 1.76, -2.35, 0.1, -0.14, -0.005, "858079")
    for i in range(11):
        for j in range(9):
            x, y = -1.76 + 0.32 * i, -2.34 + 0.26 * j
            fill = ("c6beac", "c0b8a5", "c8c0af", "cdc5b4", "bcb7a6")[
                (3 * i + j + (i * j) % 6) % 5
            ]
            s.box(x + 0.003, x + 0.317, y + 0.003, y + 0.257, -0.012, 0, fill)
    s.box(-1.76, 1.76, 0.0, 0.14, 0.0, 2.55, "dedaca")
    s.box(-1.76, 1.76, -0.039, 0.005, 0, 0.091, "b8b6a6")
    s.box(-1.755, -1.63, -2.34, 0.01, 0, 2.55, "ddd7c7")
    s.box(1.63, 1.755, -2.34, 0.01, 0, 2.55, "ddd7c7")
    for j in range(10):
        x = -1.55 + 0.312 * j
        s.box(x, x + 0.0025, -0.005, -0.001, 0.09, 1.67, "b8b4a7")
    s.section = "Oak hook rail and wall pivot"
    s.box(-1.61, 1.61, -0.032, -0.009, 0.475, 0.585, "a98b6a")
    s.box(-1.61, 1.61, -0.029, -0.015, 0.582, 0.599, "bea080")
    s.box(-0.073, 0.073, -0.058, -0.006, 0.77, 1.465, "9d9180")
    s.box(-0.056, 0.056, -0.460, -0.055, 1.396, 1.454, "b2a08b")
    s.box(-0.054, 0.054, -0.460, -0.059, 0.756, 0.803, "b2a08b")
    s.cylinder((0, PIVOT[1], 1.109), 0.035, 0.61, "838984", sides=20)
    s.cylinder((0, PIVOT[1], 1.460), 0.045, 0.017, "776c5a", sides=20)
    for arm in ("upper", "lower"):
        s.section = f"{arm} airer"
        rack(s, arm, phase)
        s.section = f"{arm} parking catch"
        stop(s, state.get("park", WORLD["park"])[arm], arm)
    for key, hook in WORLD["hooks"].items():
        s.section = f"wall hook {key}"
        x = hook["x"]
        y, z = WORLD["hook_yz"]
        s.box(x - 0.032, x + 0.032, -0.048, -0.025, z - 0.036, z + 0.031, "9f8870")
        line(s, (x, -0.046, z - 0.014), (x, y + 0.028, z - 0.028), 0.013, "a78951")
        line(s, (x, y + 0.028, z - 0.028), (x, y, z), 0.014, "b89351")
        s.cylinder((x, y, z + 0.009), 0.017, 0.016, "ad8c53", sides=18)

    # The fixed peg remains outside the front film plane in both test poses.
    s.section = "Fixed coral peg"
    fitted_peg(s, state, phase)

    # Ordinary drying-room storage and the separate loose peg.
    s.section = "Wicker clothes peg bin"
    x, y = -1.36, -0.42
    s.box(-1.57, -1.15, -0.592, -0.256, 0.714, 0.765, "ae9673")
    s.box(-1.525, -1.195, -0.54, -0.295, 0.765, 0.862, "ad976f")
    for i in range(7):
        layer = 0.765 + 0.014 * i
        rim = (0.135 + 0.008 * i, 0.115 + 0.006 * i)
        s.box(
            x - rim[0],
            x + rim[0],
            y - rim[1],
            y + rim[1],
            layer,
            layer + 0.010,
            ("a98457", "bf9e6c", "b49161")[i % 3],
        )
    s.box(-1.51, -1.205, -0.561, -0.294, 0.856, 0.880, "ba9d6d")
    s.box(-1.491, -1.224, -0.551, -0.307, 0.878, 0.889, "78877e")
    s.box(-1.520, -1.199, -0.333, -0.316, 0.861, 1.036, "b79b70")
    for x0 in (-1.478, -1.249):
        s.cylinder((x0, -0.340, 1.012), 0.013, 0.017, "85725a", sides=12)
    s.section = "Loose coral spring clip"
    for bar, fill in ((0.896, "ca715d"), (0.921, "dd8068")):
        s.solid(
            [
                (a, b, c)
                for c in (bar, bar + 0.014)
                for a, b in (
                    (-1.447, -0.486),
                    (-1.284, -0.405),
                    (-1.292, -0.385),
                    (-1.465, -0.466),
                )
            ],
            fill,
        )
    line(s, (-1.386, -0.435, 0.910), (-1.382, -0.451, 0.927), 0.011, "8b8170")
    s.section = "Side cabinet and linens"
    s.box(1.18, 1.58, -0.620, -0.205, 0.0, 0.748, "8d9a8e")
    s.box(1.157, 1.60, -0.641, -0.184, 0.745, 0.786, "b49c79")
    s.box(1.22, 1.39, -0.489, -0.305, 0.785, 0.849, "c0b8a0")
    s.box(1.23, 1.45, -0.446, -0.321, 0.847, 0.892, "939988")
    return s
