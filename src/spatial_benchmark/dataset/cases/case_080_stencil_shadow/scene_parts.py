"""Physical objects and calibrated guide uprights in the stencil bay."""

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import WORLD, sample_position
from .mesh import Surfaces


def stencil(s: Surfaces, x: float, y: float, z: float, r: float) -> None:
    s.cylinder((x, y, z), r, 0.004, "8e6e55", sides=72)
    s.cylinder((x, y, z - 0.0021), r - 0.009, 0.0019, "c08e67", sides=72)
    s.cylinder((x, y, z - 0.0034), r - 0.021, 0.0015, "b68662", sides=72)
    s.cylinder((x, y, z - 0.0044), 0.031, 0.0018, "9a785d", sides=28)
    s.section = "Clear hanging lines"
    top = 2.44 if y == 0 else 1.98
    for side in (-1, 1):
        a = x + side * (r - 0.039)
        s.tube(
            (a, y + 0.085, z + 0.002), (a, y + 0.190, top), 0.0018, "b8b5a3", sides=10
        )
    s.section = "Ceiling attachment rail"
    s.box(
        x - r - 0.06,
        x + r + 0.06,
        y + 0.187,
        y + 0.207,
        top - 0.009,
        top + 0.032,
        "a29b85",
    )


def room(s: Surfaces) -> None:
    s.box(-1.73, 1.75, -1.52, 2.24, -0.10, -0.008, "a5957f")
    finishes = ("c4b79e", "c8bba4", "cdc0a8", "c3b59c", "c9bca5")
    for i in range(16):
        for j in range(17):
            x = -1.72 + 0.216 * i
            y = -1.48 + 0.218 * j
            s.box(
                x + 0.002,
                x + 0.214,
                y + 0.002,
                y + 0.216,
                -0.014,
                0.0,
                finishes[(i * 3 + j + (i * j) % 5) % 5],
            )
    s.box(-1.74, 1.75, 2.16, 2.24, 0, 2.75, "ded1ba")
    s.box(-1.75, -1.66, -1.52, 2.18, 0, 2.72, "e0d6c0")
    s.box(1.67, 1.75, -1.52, 2.18, 0, 2.72, "e1d7c1")
    s.box(-1.71, 1.72, -1.50, 2.18, 2.63, 2.74, "e2d9c6")
    for i in range(11):
        x = -1.63 + i * 0.305
        s.box(x, x + 0.004, -1.49, 2.16, 2.627, 2.633, "c4b9a4")
    s.box(-1.66, 1.67, 0.985, 1.019, 0.0, 2.625, "cdc2aa")
    s.box(-1.447, 1.421, -0.073, 0.099, 2.437, 2.494, "a5997f")
    s.box(-1.36, 1.35, 0.090, 0.145, 2.449, 2.508, "beb298")
    s.box(-1.548, -1.249, 0.71, 0.929, 0.020, 0.805, "879282")
    s.box(-1.560, -1.232, 0.698, 0.944, 0.796, 0.840, "ad9b79")
    s.cylinder((-1.40, 0.823, 0.918), 0.075, 0.148, "af8e6d", sides=26)


def guide(s: Surfaces, x: float, y: float, paint: str) -> None:
    s.box(x - 0.024, x + 0.024, y - 0.024, y + 0.024, 0.025, 2.507, paint)
    s.box(x - 0.044, x + 0.044, y - 0.044, y + 0.044, 0.000, 0.028, paint)
    s.box(x - 0.040, x + 0.040, y - 0.041, y + 0.040, 2.494, 2.526, paint)
    for u in (-0.031, 0.031):
        s.cylinder((x + u, y, 0.03), 0.006, 0.005, "887760", sides=10)


def socket(s: Surfaces, x: float, lit: bool) -> None:
    s.cylinder((x, 0, 2.449), 0.057, 0.028, "817f69", sides=32)
    s.cylinder((x, 0, 2.433), 0.042, 0.014, "9a9377", sides=32)
    s.cylinder((x, 0, 2.426), 0.028, 0.009, "493f32", sides=32)
    if lit:
        s.cylinder((x, 0, 2.422), 0.018, 0.005, "fff0c3", sides=28)


def bracket_gauge(s: Surfaces, x: float, y: float, z: float) -> None:
    s.box(x - 0.127, x + 0.127, y - 0.028, y + 0.028, z, z + 0.012, "a8a38c")
    for off in (-0.100, 0.100):
        s.cylinder((x + off, y, z - 0.004), 0.009, 0.012, "6a6458", sides=16)


def square(s: Surfaces, state: Record, key: str) -> None:
    x, y = sample_position(state, key)
    r = WORLD["square_half_side"]
    body = WORLD["samples"][key]["color"]
    s.box(x - r, x + r, y - r, y + r, 0.004, 0.009, body)
    for dx, dy in ((-0.054, -0.052), (0.054, -0.052), (-0.054, 0.052), (0.054, 0.052)):
        s.cylinder((x + dx, y + dy, 0.0092), 0.004, 0.001, "9b9282", sides=12)


def build(state: Record) -> Surfaces:
    s = Surfaces()
    s.section = "Craft room and paving"
    room(s)
    for name, row in WORLD["guides"].items():
        s.section = f"{name} guide and shoe"
        guide(s, row["x"], WORLD["guide_y"], row["color"])
    s.section = "Installed light socket"
    socket(s, WORLD["lit_socket_x"], True)
    s.section = "Empty alternate socket"
    socket(s, WORLD["empty_socket_x"], False)
    s.section = "Stencil size gauge"
    bracket_gauge(s, 0, -0.254, 2.359)
    s.section = "Fitted opaque stencil"
    stencil(s, state["disc_x"], 0, state["height"], state["radius"])
    for key in WORLD["samples"]:
        s.section = f"Painted square {key}"
        square(s, state, key)

    s.section = "Adjacent storage bay"
    spare = WORLD["spare"]
    x, y = spare["center"]
    s.box(-0.49, 0.74, 1.49, 1.53, 1.93, 2.035, "9e9279")
    for a in (-0.30, 0.47):
        s.box(a - 0.025, a + 0.025, 1.71, 1.76, 0.0, 2.17, "ac8c6e")
    s.section = "Spare opaque stencil"
    stencil(s, x, y, spare["height"], spare["radius"])
    s.section = "Spare size gauge"
    bracket_gauge(s, x, y + 0.203, 1.963)
    s.section = "Adjacent storage bay"
    s.box(-0.68, -0.462, 1.59, 1.87, 0.017, 1.225, "9e9a81")
    s.box(-0.693, -0.447, 1.56, 1.90, 1.218, 1.251, "b4a07e")
    return s
