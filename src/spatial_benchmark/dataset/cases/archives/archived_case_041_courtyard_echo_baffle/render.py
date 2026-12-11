"""Physical courtyard surveys with a registered oblique clapper photograph."""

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
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    P3,
    Studio,
    begin,
)
from .layout import ANCHORS, K, answer


def p(u: float, v: float, z: float) -> P3:
    return u * K, v * K, z


def stamp(
    studio: Studio, key: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    z = 0.042
    pt = p(x, y, z)
    studio.rod(key, pt, 0.10, 0.037, color, lit=True)
    return pt


def create(studio: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    studio.bench(-1, 11, -1, 7, K)
    points = {
        k: stamp(studio, k, *pos, color)
        for k, pos, color in zip(
            ("origin", "east", "north"), ANCHORS[role], (AMBER, BLUE, TEAL), strict=True
        )
    }
    front, end = w["panel"]
    if role in (1, 2, 5):
        if role == 5:
            front, end = 0.62, 5.3
        tone = (0.16, 0.32, 0.30) if role != 5 else (0.34, 0.30, 0.23)
        studio.box(
            "Tall continuous reflecting panel"
            if role != 5
            else "Matte spare acoustic board",
            p((front + end) / 2, -0.09, 1.15),
            ((end - front) * K, 0.11, 2.3),
            tone,
        )
        studio.box(
            "Polished copper lip",
            p((front + end) / 2, -0.003, 1.72),
            ((end - front) * K, 0.02, 0.64),
            (0.55, 0.40, 0.23),
        )
        if role == 2:
            points["first"] = stamp(studio, "Reflector first end", front, 0, RUST)
            points["last"] = stamp(studio, "Reflector last end", end, 0, RUST)
        elif role == 1:
            cx, cy = w["clap"]
            points["clap"] = stamp(
                studio, "Red clapper's physical center mark", cx, cy, RUST
            )
            studio.box(
                "Dual clapper striker base",
                p(cx, cy + 0.29, 0.104),
                (0.20, 0.17, 0.19),
                (0.31, 0.11, 0.075),
            )
            studio.box(
                "Hinged clap stop",
                p(cx, cy + 0.40, 0.37),
                (0.30, 0.09, 0.67),
                (0.45, 0.16, 0.09),
            )
        else:
            studio.text("SPARE", p((front + end) / 2, 0.65, 0.044), 0.22, CHARCOAL)
    elif role == 3:
        x, lo, hi = w["absorber"]
        studio.box(
            "Acoustic foam absorber",
            p(x, (lo + hi) / 2, 0.90),
            (0.095, (hi - lo) * K, 1.8),
            (0.19, 0.21, 0.23),
        )
        for key, y in (("lower", lo), ("upper", hi)):
            points[key] = p(x, y, 1.85)
            studio.rod(
                f"Physical edge cap {key}", points[key], 0.075, 0.03, RUST, lit=True
            )
    else:
        for (x, y), key, col in zip(
            w["receivers"], "ABCDR", (TEAL, RUST, PURPLE, AMBER, BONE), strict=True
        ):
            points[key] = p(x, y, 0.085)
            if key == "R":
                studio.rod(
                    "Striped reference microphone",
                    points[key],
                    0.12,
                    0.11,
                    BONE,
                    lit=True,
                )
                studio.text("///", p(x, y, 0.145), 0.17, CHARCOAL)
            else:
                studio.plan_label(key, points[key], 0.13, col)

    if studio.dressed:
        studio.box(
            "Unused wooden crate",
            p(5.1, 6.3, 0.23),
            (0.56, 0.55, 0.45),
            (0.36, 0.25, 0.14),
        )
        studio.rod(
            "Rolled black acoustic blanket", p(8.9, 6.4, 0.18), 0.19, 0.31, CHARCOAL
        )
    if role == 1:
        eye = (0.55 * K, -2.5 * K, 4.3)
        look = (1.60 * K, 1.36 * K, 0.0)
        return studio.direct_panel(eye, look, 4.0, "Clapper and front corner"), points
    x, y, scale = {
        2: (4.2, 1.1, 5.6),
        3: (4, 1.23, 4.2),
        4: (6.55, 2.7, 7.4),
        5: (4.2, 1.1, 5.8),
    }[role]
    return studio.plan_camera(x * K, y * K, scale, f"Courtyard fixture {role}"), points


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        create,
        {v: answer(plan["worlds"][v]) for v in ("base", "twin")},
    )
