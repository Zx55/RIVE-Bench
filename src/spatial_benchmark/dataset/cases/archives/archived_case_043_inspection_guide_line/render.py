"""Physically open slits on keyed survey hardware."""

from bpy.types import Object
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    P3,
    Studio,
    begin,
)
from .layout import K, answer


def p(x: float, y: float, z: float) -> P3:
    return x * K, y * K, z


def make(studio: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    studio.bench(-1, 7, -3, 3, K)
    marks = {}
    for key, x, y, c in (("lo", 0, -2, BLUE), ("hi", 6, 2, AMBER)):
        marks[key] = p(x, y, 0.047)
        studio.rod(key, marks[key], 0.095, 0.065, c, lit=True)
    if role == 2:
        x = w["rail"]
        studio.box(
            "Far socket rack", p(x, 0, 0.07), (0.26, 4.0 * K, 0.12), (0.25, 0.29, 0.30)
        )
        for y, k, c in zip(
            w["sockets"], "ABCD", (TEAL, RUST, PURPLE, AMBER), strict=True
        ):
            marks[k] = p(x, y, 0.16)
            studio.plan_label(k, marks[k], 0.13, c)
    else:
        x, y = w["guide"]
        if role == 3:
            y = 1.16
        low, high = y - 0.24, y + 0.24
        c = TEAL if role == 1 else AMBER
        for a, b in ((-1.8, low), (high, 1.85)):
            studio.box(
                "Actual cast guide wall",
                p(x, (a + b) / 2, 0.43),
                (0.10, (b - a) * K, 0.86),
                (0.16, 0.33, 0.34),
            )
        for key, pos in (("left", low), ("right", high)):
            marks[key] = p(x, pos, 0.90)
            studio.rod(
                f"Fixed slit edge mark {key}", marks[key], 0.073, 0.056, c, lit=True
            )
        if role == 1:
            marks["pin"] = p(*w["pin"], 0.09)
            studio.rod("Red sight pin", marks["pin"], 0.117, 0.14, RUST, lit=True)
        else:
            studio.text("SPARE", p(x + 0.65, -1.2, 0.059), 0.16, CHARCOAL)
            studio.box(
                "Brass face key", p(x, -1.7, 0.88), (0.14, 0.19, 0.045), AMBER, lit=True
            )
    return studio.plan_camera(3 * K, 0, 9.05 * K, f"Survey {role}"), marks


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        make,
        {v: answer(plan["worlds"][v]) for v in ("base", "twin")},
    )
