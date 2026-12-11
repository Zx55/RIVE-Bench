"""Native cabinet faces, marked drive radius, and an independently measured guide rack."""

from math import pi

from bpy.types import Object

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    Studio,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer

WOOD = (0.43, 0.25, 0.13)
TRIM = (0.26, 0.34, 0.31)
METAL = (0.16, 0.20, 0.22)
GUIDES = (TEAL, RUST, PURPLE, AMBER)


def wall_word(s, word, p, look_x=True, size=0.22):
    s.text(word, p, size, BONE)
    s.scene.objects[f"Painted {word}"].rotation_euler = (
        pi / 2,
        0,
        -pi / 2 if look_x else 0,
    )


def box_room(s: Studio, half_width: int = 5) -> None:
    s.bench(-5, 6, -half_width, half_width)
    s.box(
        "Panel wall",
        (5.95, 0, 2.52),
        (0.15, 2 * half_width - 0.13, 5.0),
        (0.52, 0.49, 0.39),
    )
    s.box(
        "Secondary painted wall",
        (0, half_width - 0.08, 2.52),
        (10.95, 0.12, 4.98),
        (0.45, 0.49, 0.47),
    )
    for n in range(6):
        s.box(
            f"Upper cabinet locker {n}",
            (5.45, -4.1 + 1.6 * n, 1.07),
            (0.83, 1.5, 2.04),
            WOOD,
        )
        s.box(
            f"Locker latch {n}",
            (4.99, -4.1 + 1.6 * n, 1.38),
            (0.06, 0.19, 0.055),
            METAL,
        )


def display_side(s: Studio, w: Record, look_x: bool):
    box_room(s)
    width, depth = [v / 1000 for v in w["side"]]
    s.box("Rectangular display cabinet", (0, 0, 1.60), (depth, width, 3.12), WOOD)
    for x in (-depth / 2, depth / 2):
        for y in (-width / 2, width / 2):
            s.box(f"Dark corner strip {x} {y}", (x, y, 1.62), (0.04, 0.04, 3.15), TRIM)
    s.box("Fitted rectangle lid", (0, 0, 3.25), (depth, width, 0.18), TRIM)
    s.box(
        "Known brass corner tag",
        (-depth / 2 - 0.024, -width / 2 - 0.024, 2.8),
        (0.09, 0.25, 0.170),
        AMBER,
        lit=True,
    )
    s.rod("Turntable under the cabinet", (0, 0, 0.028), 1.80, 0.05, METAL)
    marks = {}

    def endpoint(k, v, z, col, r=0.09):
        point = (-depth / 2 - 0.042, v, z) if look_x else (v, -width / 2 - 0.042, z)
        o = s.rod(k, point, r, 0.02, col, wall=True, lit=True)
        if not look_x:
            o.rotation_euler = (pi / 2, 0, 0)
        marks[k] = point

    half = width / 2 if look_x else depth / 2
    for k, v, col in (("left", -half, TEAL), ("right", half, RUST)):
        endpoint(k, v, 2.62, col)
    for k, v, col in (("reg0", -3.25, BLUE), ("reg1", 3.25, AMBER)):
        endpoint(k, v, 0.46, col)
    base_coord = -depth / 2 - 0.05 if look_x else -width / 2 - 0.05
    center = (base_coord, 0, 0.46) if look_x else (0, base_coord, 0.46)
    dims = (0.04, 6.6, 0.105) if look_x else (6.6, 0.04, 0.105)
    s.box("Shared horizontal scale rail", center, dims, CHARCOAL)
    for j in range(-3, 4):
        p = (base_coord - 0.027, j, 0.46) if look_x else (j, base_coord - 0.027, 0.46)
        s.box(f"Horizontal tick {j}", p, (0.023, 0.020, 0.09), BONE, lit=True)
        p = (
            (p[0] - 0.026, p[1], p[2] - 0.15)
            if look_x
            else (p[0], p[1] - 0.026, p[2] - 0.15)
        )
        wall_word(s, str(j), p, look_x, size=0.125)
    camera = (
        s.wall_camera(base_coord - 2, 0, 1.82, 8.5, "Cabinet front")
        if look_x
        else s.direct_panel((0, base_coord - 4, 1.82), (0, 0, 1.82), 8.5, "Cabinet end")
    )
    return camera, marks


def fitted_stop(s: Studio, w: Record):
    box_room(s)
    s.rod("Turntable housing", (0, 0, 0.055), 4.38, 0.09, TRIM)
    s.rod("Drive plate", (0, 0, 0.124), 4.25, 0.04, (0.37, 0.40, 0.36))
    for x in range(-4, 5):
        for y in range(-4, 5):
            if x * x + y * y <= 17:
                s.box(
                    f"Calibrated pad intersection {x} {y}",
                    (x, y, 0.165),
                    (0.054, 0.06, 0.025),
                    BONE,
                    lit=True,
                )
    marks = {}
    x, y = [v / 1000 for v in w["stop"]]
    plot = (
        ("center", 0.0, 0.0, PURPLE, "Axis"),
        ("start", 4.0, 0.0, TEAL, "START"),
        ("stop", x, y, RUST, "FITTED STOP"),
        ("x0", -4.0, -4.04, BLUE, ""),
        ("x1", 4.0, -4.04, AMBER, ""),
        ("y0", -4.55, 0.0, BLUE, ""),
        ("y1", -4.55, 4.0, AMBER, ""),
    )
    for key, a, b, col, title in plot:
        p = (a, b, 0.23)
        s.rod(key, p, 0.12, 0.026, col, lit=True)
        marks[key] = p
        if title:
            s.text(title, (a, b - 0.32, 0.205), 0.185)
    for a, b, key, col in (
        (4.0, 0.0, "Continuous start radius", TEAL),
        (x, y, "Fitted stop radius", RUST),
    ):
        geometry.segment((0, 0), (a, b), 0.172, 0.055, s.surface(col, True)).name = key
    s.box(
        "Fitted mechanical stop detent",
        (x + 0.24, y + 0.15, 0.205),
        (0.33, 0.23, 0.20),
        CHARCOAL,
    )
    s.box("Separate spare latch", (-3.52, -3.52, 0.11), (0.32, 0.65, 0.14), METAL)
    s.text("spare", (-3.58, -3.92, 0.067), 0.13)
    return s.plan_camera(-0.19, 0.08, 16.0, "Installed turntable dial"), marks


def guide_rack(
    s: Studio, w: Record
) -> tuple[Object, dict[str, tuple[float, float, float]]]:
    box_room(s, half_width=7)
    s.box("Survey frames backplate", (0.40, 0, 2.11), (0.21, 11.9, 4.10), TRIM)
    marks = {}
    for i, (c, (left, right), col) in enumerate(
        zip("ABCD", w["guides"], GUIDES, strict=True)
    ):
        z = 0.70 + i * 0.86
        s.box(
            f"Guide body {c}",
            (0.28, (left + right) / 2000, z),
            (0.15, (right - left) / 1000, 0.092),
            col,
        )
        wall_word(s, c, (0.25, 0, z + 0.23), size=0.24)
        for n, y in enumerate((left / 1000, right / 1000)):
            p = (0.18, y, z)
            s.rod(c + str(n), p, 0.102, 0.021, col, wall=True, lit=True)
            marks[c + str(n)] = p
    for key, y, col in (("reg0", -5.7, BLUE), ("reg1", 5.7, AMBER)):
        p = (0.19, y, 3.81)
        s.rod(key, p, 0.09, 0.016, col, wall=True, lit=True)
        marks[key] = p
        wall_word(s, str(y), (0.16, y, 4.03), size=0.123)
    s.box(
        "Alignment center line", (0.292, 0, 2.21), (0.015, 0.02, 3.77), BONE, lit=True
    )
    wall_word(s, "ROTATION AXIS / 0", (0.16, 0, 3.98), size=0.17)
    return s.wall_camera(
        0.03, 0, 2.10, 12.9, "Guide limits relative to the rotation axis"
    ), marks


def fixture(s, w, role):
    if role <= 2:
        return display_side(s, w, role == 1)
    if role == 3:
        return fitted_stop(s, w)
    if role == 4:
        return guide_rack(s, w)
    box_room(s)
    s.box("Repair department desk", (2.0, 0.1, 0.68), (2.4, 1.7, 1.30), WOOD)
    for i in range(3):
        s.box(
            f"Unfitted packaged spare {i}",
            (2.0, 0.55 * i - 0.4, 1.38),
            (0.50, 0.28, 0.08),
            METAL,
        )
    s.text("SERVICE SPARES", (1.83, -0.63, 1.35), 0.21, BONE)
    return s.direct_panel(
        (-1.2, -3.5, 5.5), (2, 0.2, 1.26), 5.1, "Service inventory"
    ), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        fixture,
        {v: answer(w) for v, w in plan["worlds"].items()},
    )
