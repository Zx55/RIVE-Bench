"""Native component surveys and withheld optical captures of the same geometry."""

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
    P3,
    RGB,
    Studio,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import EYE_HEIGHT, UNIT, WITNESSES, answer

FLOOR = (0.43, 0.45, 0.41)
WOOD = (0.41, 0.24, 0.15)
METAL = (0.17, 0.22, 0.26)
SILVER = (0.52, 0.60, 0.64)
GREEN = (0.03, 0.84, 0.11)
WALK_COLORS = (TEAL, RUST, PURPLE, AMBER)
Marks = dict[str, P3]


def floor(s: Studio, xs: tuple[int, int], ys: tuple[int, int]) -> None:
    x0, x1 = xs
    y0, y1 = ys
    s.bench(x0, x1, y0, y1)
    s.box(
        "Pale back wall", (x1 - 0.13, (y0 + y1) / 2, 1.5), (0.23, y1 - y0, 3.05), FLOOR
    )
    if s.dressed:
        for index, y in enumerate(range(y0 + 1, y1, 3)):
            s.box(
                f"Wall cabinet {index}", (x1 - 0.4, y, 0.48), (0.44, 0.79, 0.96), WOOD
            )
            s.box(
                f"Brass pull {index}", (x1 - 0.65, y, 0.62), (0.055, 0.24, 0.042), BONE
            )


def painted(
    s: Studio, text: str, point: P3, size: float, *, roll: bool = False
) -> None:
    s.text(text, point, size, CHARCOAL)
    if roll:
        letters = max(
            (
                obj
                for obj in s.scene.objects
                if obj.type == "FONT" and obj.data.body == text
            ),
            key=lambda obj: obj.name,
        )
        letters.rotation_euler.z = pi / 2


def mark(
    s: Studio, m: Marks, name: str, p: P3, color: RGB, radius: float = 0.059
) -> None:
    s.rod(name, p, radius, 0.013, color, lit=True)
    m[name] = p


def ruler(
    s: Studio,
    m: Marks,
    axis: str,
    limits: tuple[int, int],
    cross: float,
    *,
    roll: bool = False,
    ticks: bool = True,
) -> None:
    lo, hi = limits
    for i in range(lo, hi + 1):
        if not ticks and i not in (lo, hi):
            continue
        x, y = (i, cross) if axis == "x" else (cross, i)
        dims = (0.018, 0.11, 0.012) if axis == "x" else (0.11, 0.018, 0.012)
        s.box(f"{axis} ruler tick {i}", (x, y, 0.034), dims, BONE, lit=True)
        offset = (
            (-0.20, 0.0)
            if axis == "y" and roll
            else (0.0, -0.13)
            if axis == "x"
            else (0.15, 0.0)
        )
        painted(
            s,
            f"{i:g}",
            (x + offset[0], y + offset[1], 0.046),
            0.15 if roll else 0.14,
            roll=roll,
        )
    for j, (value, color) in enumerate(zip(limits, (BLUE, AMBER), strict=True)):
        p = (value, cross, 0.064) if axis == "x" else (cross, value, 0.064)
        mark(s, m, axis + str(j), p, color, 0.073 if roll else 0.052)


def walkway(s: Studio, w: Record) -> tuple[Object, Marks]:
    floor(s, (-4, 5), (-6, 14))
    rail = w["rail_x"] / UNIT
    s.box("Fixed eye rail", (rail, 4.28, 0.083), (0.11, 17.45, 0.12), METAL)
    marks: Marks = {}
    for i, (c, col, ends) in enumerate(
        zip("ABCD", WALK_COLORS, w["walks"], strict=True)
    ):
        d0, d1 = (value / UNIT for value in ends)
        x = 0.62 + 0.51 * i
        s.box(
            f"Endpoint interval color band {c}",
            (x, (d0 + d1) / 2, 0.023),
            (0.085, d1 - d0, 0.022),
            col,
            lit=True,
        )
        for edge, y in enumerate((d0, d1)):
            s.box(
                f"Rail transfer mark {c}{edge}",
                (x / 2, y, 0.036),
                (x, 0.022, 0.011),
                col,
                lit=True,
            )
            mark(s, marks, f"{c}{edge}", (x, y, 0.068), col, 0.090)
        painted(s, c, (x + 0.24, (d0 + d1) / 2, 0.047), 0.22, roll=True)
    ruler(s, marks, "y", (-4, 13), -1.39, roll=True)
    ruler(s, marks, "x", (-2, 2), -4.18, roll=True)
    mark(s, marks, "rail", (rail, -3.93, 0.162), PURPLE, 0.079)
    painted(s, "FIXED EYE RAIL", (-0.32, 5.50, 0.043), 0.25, roll=True)
    camera = s.plan_camera(0.22, 4.48, 18.0, "Labeled rail")
    camera.rotation_euler.z = pi / 2
    return camera, marks


def mirror(s: Studio, x: float, y0: float, y1: float) -> None:
    s.box(
        "Deep silvered mirror backing",
        (x + 0.13, (y0 + y1) / 2, 1.38),
        (0.24, y1 - y0, 2.44),
        SILVER,
    )
    material = geometry.material(
        "Finite specular face", (0.91, 0.94, 0.95), shader="mirror"
    )
    geometry.block(
        "Finite mirror",
        (x + 0.004, (y0 + y1) / 2, 1.38),
        (0.008, y1 - y0, 2.44),
        material,
    )
    s.box(
        "Silver edge on the same face",
        (x + 0.008, (y0 + y1) / 2, 2.604),
        (0.016, y1 - y0, 0.010),
        SILVER,
        lit=True,
    )
    for y in (y0 - 0.062, y1 + 0.062):
        s.box(
            f"Outside mirror bracket {y}",
            (x + 0.17, y, 1.378),
            (0.27, 0.115, 2.66),
            METAL,
        )


def green_tag(s: Studio, x: float, y: float) -> None:
    s.box("Lower tag stand", (x - 0.11, y, 0.60), (0.12, 0.11, 1.20), METAL)
    s.box("Opaque rear of tag", (x - 0.035, y, EYE_HEIGHT), (0.056, 0.49, 0.39), METAL)
    s.box(
        "Reflecting-side green tag face",
        (x - 0.005, y, EYE_HEIGHT),
        (0.010, 0.47, 0.36),
        GREEN,
        lit=True,
    )
    tag = s.scene.objects["Reflecting-side green tag face"]
    tag.visible_shadow = False


def optics(s: Studio, w: Record) -> tuple[Object, Marks]:
    floor(s, (3, 10), (-4, 4))
    x = w["mirror_x"] / UNIT
    y0, y1 = (u / UNIT for u in w["mirror_y"])
    tx, ty = (u / UNIT for u in w["tag"])
    mirror(s, x, y0, y1)
    green_tag(s, tx, ty)
    marks: Marks = {}
    ruler(s, marks, "x", (4, 9), -2.85)
    ruler(s, marks, "y", (-3, 3), 8.79)
    mark(s, marks, "pane0", (x, y0, 2.632), TEAL)
    mark(s, marks, "pane1", (x, y1, 2.632), RUST)
    mark(s, marks, "paneX", (x, 0.0, 2.632), PURPLE)
    mark(s, marks, "tag", (tx, ty, EYE_HEIGHT + 0.206), GREEN)
    painted(s, "GREEN TAG", (tx - 0.53, ty + 0.25, 0.045), 0.18)
    painted(s, "SILVER FACE", (x - 0.92, 0.50, 0.045), 0.21)
    return s.plan_camera(6.49, 0.01, 12.6, "Finite silver mirror"), marks


def solid_mask(s: Studio, name: str, extent: list[int]) -> None:
    front, back, lo, hi = (u / UNIT for u in extent)
    s.box(
        name,
        ((front + back) / 2, (lo + hi) / 2, 1.18),
        (back - front, hi - lo, 2.28),
        METAL,
    )

    s.box(
        f"Dark top edge of {name}",
        ((front + back) / 2, (lo + hi) / 2, 2.322),
        (back - front, hi - lo, 0.004),
        CHARCOAL,
        lit=True,
    )


def blocker_marks(s: Studio, marks: Marks, w: Record, which: str) -> None:
    front, back, lo, hi = (u / UNIT for u in w[which])
    z = 2.355
    r = 0.041 if which == "shield" else 0.061
    span = hi - lo
    for name, p, color in (
        ("front", (front, lo + 0.25 * span, z), BLUE),
        ("back", (back, hi - 0.25 * span, z), AMBER),
        ("lo", ((front + back) / 2, lo, z), TEAL),
        ("hi", ((front + back) / 2, hi, z), RUST),
    ):
        mark(s, marks, name, p, color, r)


def sleeve_photo(s: Studio, w: Record) -> tuple[Object, Marks]:
    floor(s, (2, 6), (-2, 4))
    solid_mask(s, "Original foreground sleeve", w["sleeve"])
    s.box("Sleeve bench footing", (4, 0.75, 0.077), (0.48, 1.73, 0.13), WOOD)
    marks: Marks = {}
    ruler(s, marks, "x", (3, 5), -1.23)
    ruler(s, marks, "y", (-1, 2), 4.97)
    blocker_marks(s, marks, w, "sleeve")
    painted(s, "FIXED SLEEVE", (3.23, 0.78, 0.044), 0.19)
    return s.plan_camera(4.13, 0.47, 6.7, "Opaque sleeve footing"), marks


def shield_photo(s: Studio, w: Record) -> tuple[Object, Marks]:
    floor(s, (5, 9), (-2, 5))
    for base in (0.08, 3.15):
        s.box(
            f"Matched low mounting socket {base}",
            (7, base + 0.215, 0.095),
            (0.46, 0.67, 0.18),
            WOOD,
        )
        for offset in (-0.102, 0.102):
            s.box(
                f"Open keyed jaw {base} {offset}",
                (7 + offset, base + 0.215, 0.215),
                (0.075, 0.43, 0.11),
                SILVER,
            )
        painted(
            s,
            "LOWER SEAT" if base < 1 else "UPPER SEAT",
            (6.45, base + 0.215, 0.048),
            0.14,
        )
        for y in (base - 0.079, base + 0.509):
            s.rod(f"Mounting bolt {y}", (7.17, y, 0.21), 0.041, 0.03, CHARCOAL)
    solid_mask(s, "Fitted opaque shield", w["shield"])
    marks: Marks = {}
    ruler(s, marks, "x", (6, 8), -0.66)
    ruler(s, marks, "y", (-1, 4), 7.87)
    blocker_marks(s, marks, w, "shield")
    painted(s, "RETURN SHIELD MOUNT", (7.0, 2.0, 0.06), 0.16)
    return s.plan_camera(7.02, 1.58, 10.55, "Fitted rear shield"), marks


def spare(s: Studio) -> tuple[Object, Marks]:
    floor(s, (-2, 5), (-3, 3))
    s.box("Shelf worktop", (2.1, 0.5, 0.77), (2.21, 1.36, 0.16), WOOD)
    for x in (1.1, 3.1):
        for y in (-0.08, 1.1):
            s.box(f"Table leg {x} {y}", (x, y, 0.36), (0.13, 0.13, 0.71), METAL)
    s.box("Small tool tray", (2.12, 0.49, 0.92), (1.20, 0.63, 0.16), SILVER)
    s.rod("Spare red-tag assembly", (2.12, 0.52, 1.075), 0.22, 0.19, RUST, lit=True)
    painted(s, "SPARE", (2.11, -0.09, 0.87), 0.23)
    return s.direct_panel(
        (-0.6, -3.8, 4.64), (2.03, 0.58, 0.91), 5.85, "Separate storage"
    ), {}


def private_reflection(s: Studio, w: Record, eye: float) -> tuple[Object, Marks]:
    floor(s, (-1, 11), (-5, 14))
    x = w["mirror_x"] / UNIT
    y0, y1 = (u / UNIT for u in w["mirror_y"])
    tx, ty = (u / UNIT for u in w["tag"])
    mirror(s, x, y0, y1)
    green_tag(s, tx, ty)
    solid_mask(s, "Original opaque foreground sleeve", w["sleeve"])
    solid_mask(s, "Fitted opaque return shield", w["shield"])
    s.scene.cycles.max_bounces = 5
    s.scene.cycles.glossy_bounces = 3
    vx = 2 * x - tx
    bounce = eye + x * (ty - eye) / vx
    camera = geometry.perspective((0, eye, EYE_HEIGHT), (x, bounce, EYE_HEIGHT), 34)
    return camera, {"image_of_tag": (vx, ty, EYE_HEIGHT)}


def fixture(s: Studio, w: Record, role: int) -> tuple[Object, Marks]:
    match role:
        case 1:
            return spare(s)
        case 2:
            return walkway(s, w)
        case 3:
            return optics(s, w)
        case 4:
            return sleeve_photo(s, w)
        case 5:
            return shield_photo(s, w)
        case _:
            return private_reflection(s, w, WITNESSES[role - 6] / UNIT)


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    keys = {name: answer(w) for name, w in plan["worlds"].items()}
    return begin(plan, request, preset, fixture, keys)
