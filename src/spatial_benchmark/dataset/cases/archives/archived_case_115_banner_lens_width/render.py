"""A physical sample rack and a separate overhead view of the rigging hardware."""

from math import pi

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

CLOTH = (TEAL, RUST, PURPLE, AMBER)
TIMBER = (0.43, 0.25, 0.14)
IRON = (0.19, 0.25, 0.31)


def wall_text(studio, label, x, y, z, color=BONE, size=0.22):
    studio.text(label, (x, y, z), size, color)
    studio.scene.objects[f"Painted {label}"].rotation_euler = (pi / 2, 0, -pi / 2)


def fabric_rack(s: Studio, world: Record):
    s.bench(-3, 3, -4, 4)
    s.box(
        "Workshop plaster wall", (0.55, 0, 2.12), (0.16, 7.65, 4.22), (0.49, 0.50, 0.46)
    )
    for anchor in (-2.80, 2.80):
        s.box(
            f"Timber rack upright {anchor}",
            (0.4, anchor, 1.98),
            (0.17, 0.21, 3.86),
            TIMBER,
        )
    marks = {}
    for i, (c, color, width) in enumerate(
        zip("ABCD", CLOTH, world["widths"], strict=True)
    ):
        z = 0.79 + i * 0.85
        s.box(f"Rack rest {c}", (0.26, 0, z - 0.31), (0.19, 5.6, 0.096), TIMBER)
        s.box(f"Cut fabric {c}", (0.245, 0, z), (0.076, width / 1000, 0.45), color)
        wall_text(s, c, 0.19, 0, z, BONE, 0.30)
        for j, y in enumerate((-width / 2000, width / 2000)):
            p = (0.184, y, z)
            name = f"{c}{j}"
            s.rod(name, p, 0.079, 0.013, color, wall=True, lit=True)
            marks[name] = p
    for name, y, color in (("reg0", -3.0, BLUE), ("reg1", 3.0, AMBER)):
        p = (0.36, y, 4.02)
        s.rod(name, p, 0.094, 0.019, color, wall=True, lit=True)
        wall_text(s, str(int(y)), 0.318, y, 4.19, size=0.14)
        marks[name] = p
    s.box("Fabric workshop measure", (0.386, 0, 4.02), (0.046, 6.07, 0.12), CHARCOAL)
    for j in range(-3, 4):
        s.box(
            f"Ruler division {j}",
            (0.354, j, 4.02),
            (0.012, 0.012, 0.088),
            BONE,
            lit=True,
        )
    s.box("Stowed bracket equipment", (0.19, -3.4, 0.25), (0.44, 0.48, 0.47), IRON)
    return s.wall_camera(0.05, 0, 2.18, 7.35, "Rigging samples"), marks


def sockets(s: Studio, world: Record):
    s.bench(-6, 13, -11, 14)
    s.box(
        "North hanging bay wall",
        (3.5, 13.96, 1.05),
        (19.15, 0.16, 2.16),
        (0.43, 0.47, 0.46),
    )
    s.box("Wooden storage wall", (3.5, -10.89, 1.04), (19.15, 0.20, 2.18), TIMBER)
    for i in range(9):
        s.box(
            f"Workshop locker {i}", (-5 + i * 1.97, 13.3, 0.46), (1.73, 0.95, 0.9), IRON
        )
        s.box(
            f"Locker grip {i}", (-5 + i * 1.97, 12.78, 0.54), (0.48, 0.035, 0.042), BONE
        )
    for xi in range(-5, 13):
        s.box(
            f"Depth tick {xi}", (xi, -0.69, 0.037), (0.025, 0.2, 0.024), BONE, lit=True
        )
        if xi % 2 == 0:
            s.text(str(xi), (xi, -0.98, 0.063), 0.26, CHARCOAL)
    marks = {}
    for c, color, x, y in zip(
        "ABCD", CLOTH, world["depths"], world["lateral"], strict=True
    ):
        x, y = x / 1000, y / 1000
        s.box(f"Empty rail {c}", (x, y, 1.92), (0.066, 0.80, 0.11), IRON)
        s.box(f"Stand {c}", (x, y, 0.94), (0.097, 0.094, 1.87), IRON)
        s.plan_label(c, (x, y, 0.095), 0.43, color)
        p = (x, y + 0.64, 0.05)
        s.rod(c, p, 0.146, 0.02, color, lit=True)
        marks[c] = p
    for name, x, color in (("reg0", -5.0, BLUE), ("reg1", 12.0, AMBER)):
        p = (x, -1.50, 0.06)
        s.rod(name, p, 0.163, 0.028, color, lit=True)
        s.text(str(int(x)), (x, -1.95, 0.05), 0.32)
        marks[name] = p
    for x in (-4.0, 0.0):
        s.rod(f"Socket {x}", (x, 0, 0.09), 0.38, 0.10, IRON)
        if world["eye"] / 1000 == x:
            s.box("Active camera mount", (x, 0, 0.26), (0.47, 0.37, 0.22), CHARCOAL)
            s.box(
                "Camera pointing along aisle",
                (x + 0.27, 0, 0.28),
                (0.18, 0.21, 0.17),
                IRON,
            )
            s.text("Camera", (x, 0.68, 0.054), 0.27)
            p = (x, 0.39, 0.085)
            s.rod("eye", p, 0.118, 0.016, PURPLE, lit=True)
            marks["eye"] = p
        else:
            s.text("Spare", (x, 0.65, 0.052), 0.27)
    return s.plan_camera(3.5, 1.5, 36.8, "Mounted camera survey"), marks


def fixture(s, world, role):
    if role == 1:
        return fabric_rack(s, world)
    if role == 2:
        return sockets(s, world)
    s.bench(-2, 5, -3, 3)
    s.box("Camera parts work table", (2, 0.2, 0.61), (2.2, 1.7, 1.19), TIMBER)
    s.box("Storage caddy", (2, 0.15, 1.26), (1.26, 0.76, 0.19), IRON)
    s.box("Capped spare lens", (2.12, 0.32, 1.44), (0.67, 0.32, 0.17), CHARCOAL)
    s.text("SPARE PARTS", (2.12, -0.60, 1.21), 0.22, BONE)
    return s.direct_panel((-0.7, -4, 3.9), (2, 0.2, 0.9), 5.3, "Equipment service"), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    answers = {key: answer(item) for key, item in plan["worlds"].items()}
    return begin(plan, request, preset, fixture, answers)
