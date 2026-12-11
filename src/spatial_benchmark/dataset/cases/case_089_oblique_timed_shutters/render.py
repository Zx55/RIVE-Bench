"""Physical oblique beam stations and clocked opaque shutter frames."""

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


def mark(
    st: Studio, key: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    at = p(x, y, 0.085)
    st.rod(key, at, 0.075, 0.060, color, lit=True)
    return at


def build(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    st.bench(-1, 8, -3, 5, K)
    pts = {
        "lo": mark(st, "Blue shared reference", 0, -3, BLUE),
        "hi": mark(st, "Amber shared reference", 7, 4, AMBER),
    }
    if role == 1:
        pts["lamp"] = mark(st, "Red point emitter", 0, 0, RUST)
        st.box(
            "Emitter cabinet",
            p(-0.5, -0.15, 0.12),
            (0.29, 0.39, 0.27),
            (0.43, 0.17, 0.09),
        )
        for x, key, c in ((2, "one", TEAL), (4, "two", RUST)):
            st.box(
                f"Long guide rail {key}",
                p(x, 0.4, 0.10),
                (0.078, 7.1 * K, 0.085),
                (0.20, 0.30, 0.33),
            )
            pts[key] = mark(st, f"Station {key}", x, -2.65, c)
        for y, key, c in zip(
            w["targets"], "ABCD", (TEAL, RUST, PURPLE, AMBER), strict=True
        ):
            pts[key] = p(6, y, 0.07)
            st.plan_label(key, pts[key], 0.102, c)
    elif role in (2, 3, 5):
        instant = 0 if role == 2 else 1 if role == 3 else 0.55
        shift_a = w["initial"] + w["speed"][0] * instant
        shift_b = w["speed"][1] * instant
        for x, key, a, b, col in (
            (2, "a", -1.4 + shift_a, -0.5 + shift_a, TEAL),
            (4, "b", 2.3 + shift_b, 4.76 + shift_b, RUST),
        ):
            for lo, hi in ((-2.8, a), (b, 4.99)):
                st.box(
                    "Actual opaque shutter segment",
                    p(x, (lo + hi) / 2, 0.43),
                    (0.10, (hi - lo) * K, 0.86),
                    (0.17, 0.26, 0.31),
                )
            for boundary, edge in (("begin", a), ("end", b)):
                loc = p(x, edge, 0.91)
                pts[f"{key}-{boundary}"] = loc
                st.rod(
                    f"Shutter endpoint {key} {boundary}",
                    loc,
                    0.068,
                    0.04,
                    col,
                    lit=True,
                )
        pts["carrier"] = mark(st, "Near carriage stop flag", 1.35, shift_a, TEAL)
        st.text(
            ("START" if role == 2 else "LATER") if role != 5 else "SPARE",
            p(5.7, -2.50, 0.065),
            0.19,
            CHARCOAL,
        )
        st.box(
            "Keyed fixed control housing",
            p(6.1, -1.95, 0.10),
            (0.22, 0.28, 0.24),
            AMBER if role != 5 else CHARCOAL,
        )
    else:
        st.box(
            "Rigid common cutoff track",
            p(1.35, 0.49, 0.12),
            (0.12, 4.1 * K, 0.20),
            (0.23, 0.30, 0.34),
        )
        pts["stop"] = p(1.35, w["stop"], 0.23)
        st.rod("Fixed green endstop", pts["stop"], 0.091, 0.08, TEAL, lit=True)
        st.text("STOP", p(2.0, w["stop"], 0.053), 0.18, CHARCOAL)
    return st.plan_camera(3.3 * K, 0.88 * K, 13.4 * K, f"Fixed view {role}"), pts


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        build,
        {v: answer(plan["worlds"][v]) for v in ("base", "twin")},
    )
