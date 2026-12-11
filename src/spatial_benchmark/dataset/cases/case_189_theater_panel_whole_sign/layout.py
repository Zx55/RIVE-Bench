"""Two finite acoustic panels, four eye studs and an unoccluded native sign survey."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import (
    PALETTE,
    Space,
    make_layout,
)
from spatial_benchmark.dataset.authoring.spec import Record

CASE_ID = "theater_panel_whole_sign"
QUERY = "whole_sign_through_two_finite_panels"
TITLE = "Theatre wing and reversible acoustic panels"
QUESTION = (
    "From which marked studs can you see the entire green sign through both fitted "
    "panels? Treat each stud as an eye position 1.52 m above the floor. Select all that apply."
)
OPTIONS = {k: f"Stud {k}" for k in "ABCD"}
SOURCE = (1, 2, 4, 5)
RELEASE = (1, 2, 3, 4, 5)
FIELDS = tuple(f"{pane}{k}" for k in OPTIONS for pane in ("near", "far"))
EYES = (-2000, -800, 800, 2000)
BASE = ((1970, 2030, -1000, 1000, 1180, 2450), (4970, 5030, -20, 1040, 1290, 2620))
TWIN = (BASE[0], (4970, 5030, -1040, 20, 1290, 2620))
OTHER = ((1970, 2030, 160, 1970, 1180, 2450), BASE[1])
TARGET = (8000, -200, 200, 1870, 2130)
EYE_Z = 1520
WALL = (118, 129, 116)
FABRIC = ((118, 111, 97), (112, 119, 100))
COPPER = (245, 116, 80)
BLUE = (79, 196, 209)
GOLD = (243, 199, 67)
SIGN = (82, 160, 111)
GROUND = (167, 153, 131)
FRAME = ((-0.32, 0.48), (1.49, 2.49))


def clearance(y: int, obstruction: tuple[int, ...]) -> int:
    near, far, yl, yr, zl, zu = obstruction
    target_x, sy0, sy1, sz0, sz1 = TARGET
    values = []
    for x in (near, far):
        for dy, z in product((sy0, sy1), (sz0, sz1)):
            ay = (y * (target_x - x) + dy * x) / target_x
            az = (EYE_Z * (target_x - x) + z * x) / target_x
            values.extend((ay - yl, yr - ay, az - zl, zu - az))
    return int(min(values))


def physical_state(panels: tuple[tuple[int, ...], ...]) -> dict[str, int]:
    return dict(
        zip(
            FIELDS, (clearance(y, panel) for y in EYES for panel in panels), strict=True
        )
    )


def verdict(w: dict[str, int]) -> str:
    return "".join(k for k in OPTIONS if w["near" + k] > 0 and w["far" + k] > 0)


def face_mark(
    s: Space, key: str, x: float, y: float, z: float, shade: tuple[int, int, int] = BLUE
) -> str:
    s.mark(key, (x, y, z), shade, 0.039)
    return key


def panel(s: Space, name: str, room: tuple[int, ...], index: int) -> tuple[str, ...]:
    front, back, min_y, max_y, low, high = (p / 1000 for p in room)
    middle = (front + back) / 2
    depth = back - front
    width = 2.73
    ceiling = 2.96
    color = FABRIC[index]
    for y0, y1, z0, z1 in (
        (-width, min_y, 0, ceiling),
        (max_y, width, 0, ceiling),
        (min_y, max_y, 0, low),
        (min_y, max_y, high, ceiling),
    ):
        s.box(
            (middle, (y0 + y1) / 2, (z0 + z1) / 2),
            (depth, y1 - y0, z1 - z0),
            color,
            "Acoustic panel solid",
        )
    for x, y, key in ((front, -2.59, "front"), (back, 2.59, "back")):
        s.mark(name + key, (x, y, 3.00), GOLD, 0.047)
    observe_at = (front - 0.055) if not index else (back + 0.055)
    features = (
        ("ref0", -1.50, 1.49),
        ("refY", 1.50, 1.49),
        ("refZ", -1.50, 2.49),
        ("left", min_y, low),
        ("right", max_y, high),
    )
    for key, yy, zz in features:
        prefix = name + key
        is_edge = key in ("left", "right")
        face_mark(s, prefix, observe_at, yy, zz, COPPER if is_edge else BLUE)
        behind = observe_at - (0.035 if index else -0.035)
        if is_edge:
            s.box(
                (behind, yy + (0.034 if key == "right" else -0.034), zz),
                (0.04, 0.064, 0.088),
                (94, 99, 89),
                "Aperture edge tab holder",
            )
        else:
            s.box(
                (behind, yy, zz),
                (0.042, 0.091, 0.091),
                (84, 99, 90),
                "Calibrated face tack holder",
            )
    # Rigid, asymmetric handing plate follows the fitted panel face.
    hinge_side = -1 if (index == 0 or max_y > 0.1) else 1
    for k, yv in enumerate((2.20 * hinge_side, 2.37 * hinge_side, 2.22 * hinge_side)):
        s.cylinder(
            (middle, yv, 1.65 + k * 0.17), 0.043, 0.11, COPPER, "Numbered keeper screw"
        )
    return tuple(name + v for v in ("ref0", "refY", "refZ", "left", "right"))


def wing(w: dict[str, int]) -> Space:
    # The sign and near panel remain exactly the same when the back panel is reversed.
    active_far = BASE[1] if w == physical_state(BASE) else TWIN[1]
    s = Space(lighting=(0.55, 390))
    s.floor((4, 0), (12.7, 8.1), color=GROUND)
    for x in range(-2, 12):
        s.box((float(x), 0, 0.004), (0.013, 8, 0.002), (139, 129, 117), "Floor joints")
    for y in range(-4, 5):
        s.box(
            (4, float(y), 0.004), (12.6, 0.010, 0.003), (139, 129, 117), "Floor joints"
        )
    for y in (-3.12, 3.12):
        s.box((4, y, 1.46), (10.65, 0.24, 2.91), WALL, "Theater wing wall")
    for y in (-3.02, 3.02):
        for x in (-0.2, 2.85, 5.8, 8.85):
            s.box((x, y, 1.02), (0.14, 0.10, 2.01), (128, 115, 100), "Fixed wall stud")
    s.box((8.99, 0, 1.42), (0.14, 6.13, 2.81), WALL, "Back wall")
    s.box((8.04, 0, 2.0), (0.08, 0.40, 0.26), SIGN, "Finite exit sign")
    for dz in (-0.068, 0.068):
        s.beam(
            (7.991, -0.078, 2.0 + dz),
            (7.991, 0.075, 2.0),
            0.023,
            (217, 227, 212),
            "Sign arrow",
        )
    keys = []
    for k, yy, color in zip(OPTIONS, EYES, PALETTE[:4], strict=True):
        y = yy / 1000
        s.cylinder((0, y, 0.735), 0.048, 1.47, (112, 104, 89), "Seat eye standard")
        s.mark(k, (0, y, 1.52), color, 0.067)
        s.label(k, (-0.24, y - 0.055, 0.02), 0.18)
        keys.append(k)
    for name, x, y in (
        ("plan0", -0.64, -2.69),
        ("planX", 0.36, -2.69),
        ("planY", -0.64, -1.69),
    ):
        s.mark(name, (x, y, 0.015), BLUE, 0.066)
        keys.append(name)
    near = panel(s, "near", BASE[0], 0)
    far = panel(s, "far", active_far, 1)
    sign = []
    for key, y, z in (
        ("signref0", -0.32, 1.49),
        ("signrefY", 0.48, 1.49),
        ("signrefZ", -0.32, 2.49),
        ("signLow", -0.20, 1.87),
        ("signHigh", 0.20, 2.13),
    ):
        sign.append(
            face_mark(
                s, key, 7.977, y, z, COPPER if key in ("signLow", "signHigh") else BLUE
            )
        )
    s.mark("planeSign", (8.0, -1.68, 2.61), GOLD, 0.060)
    s.box((8.07, -1.68, 1.33), (0.12, 0.093, 2.58), WALL, "Fixed back-wall survey rod")
    s.beam(
        (8.002, -0.32, 1.45),
        (8.002, -0.32, 2.56),
        0.042,
        (118, 125, 111),
        "Back datum rod",
    )
    for x, y in (
        (7.53, 2.47),
        (-0.74, 2.63),
        (7.76, -2.54),
        (9.62, -2.15),
        (3.14, -2.91),
    ):
        s.clutter((x, y, 0.25), (143, 110, 81), (0.63, 0.52, 0.50))
    s.box(
        (9.63, -1.8, 1.01),
        (0.18, 1.71, 2.01),
        (128, 128, 112),
        "Spare panel in loading hall",
    )
    s.shot(
        (4.0, 0, 14),
        (4.0, 0, 0),
        10.34,
        *keys,
        "nearfront",
        "nearback",
        "farfront",
        "farback",
        "planeSign",
        height_pixels=885,
    )
    s.shot((6.16, 1.08, 1.92), (5.0, 0.17, 1.92), 4.10, *far)
    s.shot((10.35, -3.20, 1.71), (9.53, -1.53, 0.88), 3.22)
    s.shot((0.87, 2.17, 1.91), (2.0, 0.17, 1.91), 4.13, *near)
    s.shot((7.08, -0.79, 1.97), (8.0, 0, 1.97), 2.07, *sign, height_pixels=840)
    return s


def layout() -> Record:
    return make_layout(
        FIELDS,
        {"base": physical_state(BASE), "twin": physical_state(TWIN)},
        wing,
        verdict,
    )
