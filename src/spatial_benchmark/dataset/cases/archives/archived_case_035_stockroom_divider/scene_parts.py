"""Named native bevels and fastener pairs of the approved shelf."""

from spatial_benchmark.dataset.authoring.spec import Record

from .layout import WORLD, pattern
from .mesh import Surfaces


def mount_heads(s: Surfaces, x: float, kind: str, below: bool = False) -> None:
    z = 1.374 if below else 1.479
    y_front, y_back = -0.045, 0.183
    brass = "ac864a"
    if kind == "square":
        s.box(
            x - 0.026, x + 0.026, y_front - 0.026, y_front + 0.026, z, z + 0.025, brass
        )
        s.box(
            x - 0.022,
            x + 0.022,
            y_front - 0.022,
            y_front + 0.022,
            z - 0.002,
            z + 0.003,
            "b89553",
        )
        s.cylinder((x, y_back, z + 0.012), 0.031, 0.026, "657375", sides=24)
        s.cylinder((x, y_back, z + 0.013), 0.015, 0.032, "7c8886", sides=14)
    else:
        s.cylinder((x, y_front, z + 0.011), 0.027, 0.027, brass, sides=28)
        s.cylinder((x, y_back, z + 0.012), 0.023, 0.026, "657375", sides=12)
        s.cylinder((x, y_back, z + 0.013), 0.011, 0.032, "7e8988", sides=12)
    for y in (y_front, y_back):
        if below:
            s.cylinder((x, y, 1.419), 0.011, 0.077, "6e7267", sides=12)
        else:
            s.cylinder((x, y, 1.464), 0.011, 0.053, "777a73", sides=12)


def carton(s: Surfaces, origin: float, width: float) -> None:
    h, d = WORLD["display_carton"]["height"], WORLD["display_carton"]["depth"]
    cx = origin + 0.35
    y0, y1, z0, z1 = -0.572, -0.572 + d, 0.547, 0.547 + h
    s.box(cx - width / 2, cx + width / 2, y0, y1, z0, z1, "b5a078")
    s.box(
        cx - width / 2 + 0.006,
        cx + width / 2 - 0.006,
        y0 - 0.008,
        y0 + 0.003,
        z0 + 0.007,
        z1 - 0.004,
        "c5b18a",
    )
    s.box(
        cx - width / 2 + 0.003,
        cx + width / 2 - 0.003,
        y0 - 0.004,
        y1 + 0.002,
        z1 - 0.014,
        z1 + 0.002,
        "c9b38a",
    )
    s.box(
        cx - 0.031, cx + 0.030, y0 - 0.008, y1 + 0.002, z1 - 0.001, z1 + 0.004, "b39b67"
    )
    s.box(
        cx - 0.052, cx + 0.055, y0 - 0.012, y0 - 0.009, z0 + 0.118, z0 + 0.174, "a8a18b"
    )
    for a in range(4):
        s.box(
            cx - 0.042,
            cx + 0.037 - a * 0.010,
            y0 - 0.014,
            y0 - 0.013,
            z0 + 0.131 + a * 0.009,
            z0 + 0.133 + a * 0.009,
            "736e60",
        )


def cabinet(s: Surfaces, origin: float, state: Record, display: bool) -> None:
    label = "queried" if display else "neighbor"
    s.section = f"{label} shelf sides and roof"
    x0, x1 = (origin + x for x in WORLD["side_faces"])
    y0, y1 = WORLD["opening_y"]
    floor_z = WORLD["floor_z"]
    roof = WORLD["roof_z"]
    for a, b in ((x0 - 0.057, x0), (x1, x1 + 0.057)):
        s.box(a, b, y0 - 0.053, y1 + 0.036, 0.522, roof + 0.008, "8e9b86")
        s.box(
            a + 0.007, b - 0.007, y0 - 0.068, y0 - 0.052, 0.531, roof + 0.012, "a7b09b"
        )
    s.box(
        x0 - 0.054,
        x1 + 0.054,
        y0 - 0.045,
        y1 + 0.019,
        floor_z - 0.051,
        floor_z,
        "849282",
    )
    s.box(
        x0 - 0.058,
        x1 + 0.058,
        y0 - 0.051,
        y1 + 0.025,
        WORLD["underside_z"],
        roof,
        "899984",
    )
    s.box(
        x0 - 0.046,
        x1 + 0.046,
        y0 - 0.040,
        y1 + 0.017,
        roof - 0.009,
        roof + 0.006,
        "b7b09a",
    )
    s.box(
        x0 - 0.049,
        x1 + 0.049,
        y0 - 0.068,
        y0 - 0.043,
        floor_z - 0.037,
        floor_z + 0.031,
        "899981",
    )
    s.box(
        x0 - 0.047,
        x1 + 0.047,
        y0 - 0.065,
        y0 - 0.044,
        roof - 0.053,
        roof + 0.006,
        "899783",
    )

    s.section = f"{label} roll front and base"
    # The facade hides the live divider in the overall measurement image.
    s.box(
        x0,
        x1,
        y0 - 0.048,
        y0 - 0.028,
        floor_z - 0.004,
        WORLD["underside_z"] + 0.008,
        "b1aa8e",
    )
    s.box(
        x0 - 0.054,
        x1 + 0.054,
        y0 - 0.058,
        y0 - 0.027,
        roof - 0.008,
        roof + 0.042,
        "9da38d",
    )
    s.box(
        x0 - 0.052,
        x1 + 0.052,
        y0 - 0.055,
        y0 - 0.029,
        roof + 0.041,
        roof + 0.049,
        "acb29b",
    )
    for j in range(13):
        z = floor_z + 0.031 + j * 0.0363
        s.box(
            x0 + 0.005,
            x1 - 0.005,
            y0 - 0.053,
            y0 - 0.043,
            z,
            z + 0.031,
            ("bdb39b", "b8ae93", "c2baa3")[(j * 3 + j // 4) % 3],
        )
    h = origin + WORLD["rails"]["center"]["x"]
    s.box(
        h - 0.024,
        h + 0.024,
        y0 - 0.078,
        y0 - 0.060,
        floor_z + 0.076,
        floor_z + 0.194,
        "7b867a",
    )
    s.tube(
        (h, y0 - 0.095, floor_z + 0.082),
        (h, y0 - 0.095, floor_z + 0.189),
        0.016,
        "8f9a8c",
        sides=12,
    )
    s.box(x0 - 0.051, x1 + 0.045, -0.641, -0.252, 0.501, 0.546, "a09276")
    s.box(x0 - 0.053, x1 + 0.050, -0.651, -0.252, 0.533, 0.545, "b2a284")
    s.box(x0 - 0.053, x1 + 0.046, -0.293, 0.241, 0.086, 0.502, "929a82")
    for i in range(4):
        a = x0 + 0.015 + i * (x1 - x0) / 4
        b = x0 + 0.435 + i * (x1 - x0) / 4
        s.box(a, b, -0.314, -0.285, 0.180, 0.467, "87947f")
        s.tube(
            (a + 0.082, -0.336, 0.415),
            (a + 0.220, -0.336, 0.415),
            0.012,
            "a1977f",
            sides=12,
        )

    for rail, p in WORLD["rails"].items():
        x = origin + p["x"]
        f = x + WORLD["stud_offset"]
        s.box(f - 0.040, f + 0.039, -0.107, 0.241, roof + 0.005, roof + 0.016, "98998a")
        s.section = f"{label} {rail} roof studs"
        mount_heads(s, f, pattern(rail, state))
        s.section = f"{label} shelf sides and roof"
    s.section = f"{label} live divider and flange"
    center = origin + WORLD["rails"][state["installed"]]["x"]
    h = WORLD["divider_thickness"] / 2
    s.box(
        center - h,
        center + h,
        y0 + 0.015,
        y1 - 0.015,
        floor_z,
        WORLD["underside_z"] - 0.016,
        "729083",
    )
    s.box(
        center - h - 0.002,
        center + 0.085,
        -0.101,
        0.232,
        1.394,
        WORLD["underside_z"],
        "7c998c",
    )
    s.box(center + h, center + h + 0.010, -0.101, 0.232, 1.329, 1.396, "6b887b")
    s.box(
        center - h - 0.003,
        center - h + 0.002,
        y0 + 0.018,
        y1 - 0.018,
        1.344,
        1.370,
        "8daba2",
    )
    s.section = f"{label} engaged stud pair"
    mount_heads(
        s, center + WORLD["stud_offset"], pattern(state["installed"], state), True
    )
    if display:
        s.section = "Sample carton"
        carton(s, origin, state["carton_width"])


def build(state: Record) -> Surfaces:
    s = Surfaces()
    s.box(-1.75, 4.06, -2.94, 1.31, -0.083, 0, "ab9d84")
    for i in range(37):
        x = -1.75 + i * 0.157
        s.box(
            x,
            x + 0.153,
            -2.94,
            1.28,
            -0.009,
            0.004,
            ("ab9a82", "b7a68d", "ad9d85", "baa990")[i % 4],
        )
    s.box(-1.74, 4.06, 1.19, 1.32, 0, 2.78, "ddd6c2")
    s.box(-1.74, -1.63, -2.91, 1.19, 0, 2.75, "d8d0bb")
    s.box(-1.62, 4.03, 1.158, 1.18, 0.007, 0.108, "b6ad98")
    cabinet(s, 0, state, True)
    cabinet(
        s,
        WORLD["neighbor_x"],
        {"installed": "center", "carton_width": 0.333, "swap_studs": False},
        False,
    )
    s.section = "Stockroom shell and ordinary supplies"
    for x, z, r, tint in (
        (-0.71, 0.614, 0.078, "ada18b"),
        (-0.52, 0.604, 0.071, "a38e6d"),
        (1.33, 0.160, 0.109, "9c8868"),
    ):
        s.cylinder((x, -0.450, z), r, 0.127, tint, sides=26)
        s.cylinder((x, -0.450, z + 0.067), r + 0.004, 0.008, "a9a090", sides=24)
    s.box(1.26, 1.59, -0.580, -0.244, 0.198, 0.236, "b18c67")
    s.box(1.25, 1.62, -0.592, -0.232, 0.231, 0.247, "b59571")
    return s
