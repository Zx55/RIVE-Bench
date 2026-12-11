"""Render three actual side silhouettes of the same locked elliptical drum."""

from math import atan2, cos, pi, sin, sqrt
import bpy
from bpy.types import Object
from spatial_benchmark.blender import geometry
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
from .layout import CENTERS, K, answer

COLORS = (TEAL, RUST, PURPLE, AMBER)
STATIONS = (BLUE, RUST, TEAL)


def p(x: float, y: float, z: float) -> P3:
    return x * K, y * K, z


def peg(
    st: Studio,
    name: str,
    x: float,
    y: float,
    z: float,
    color: tuple[float, float, float],
) -> P3:
    v = p(x, y, z)
    st.rod(name, v, 0.062, 0.034, color, lit=True)
    return v


def slice_photo(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    idx = role - 2 if role != 7 else 0
    axis_index = w["station_order"].index(idx) if role != 7 else 0
    local = axis_index * pi / 2 if axis_index < 2 else pi / 4
    right = (cos(local), sin(local))
    axis = (-right[1], right[0])

    def local_point(u: float, x: float, z: float) -> P3:
        return p(u * right[0] + x * axis[0], u * right[1] + x * axis[1], z)

    shadow = st.box(
        "Illuminated matte profile chart",
        local_point(0, 4, 1.8),
        (8.2 * K, 0.07, 3.5),
        (0.72, 0.71, 0.66),
        lit=True,
    )
    shadow.rotation_euler.z = local
    x, y, plus = w["measures"] if role != 7 else (5.8, 4.7, 6.8)
    half_cross = plus - (x + y) / 2
    eigen_span = sqrt((x - y) ** 2 + 4 * half_cross**2)
    major = sqrt((x + y + eigen_span) / 2)
    minor = sqrt((x + y - eigen_span) / 2)
    yaw = 0.5 * atan2(2 * half_cross, x - y)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=192, radius=1, depth=1.72, location=(0, 0, 1.74)
    )
    drum = bpy.context.object
    drum.name = "Same oriented opaque elliptical drum"
    drum.scale.x, drum.scale.y = (major * K, minor * K)
    drum.rotation_euler.z = yaw
    drum.data.materials.append(st.surface((0.018, 0.022, 0.026), True))
    marks = {}
    for key, u, col in (("lo", -3.6, BLUE), ("hi", 3.6, AMBER)):
        marks[key] = local_point(u, 3.91, 0.47)
        st.rod(f"{key} frame ruler stud", marks[key], 0.073, 0.03, col, lit=True)
    for i in range(-3, 4):
        tick = st.box(
            "Visible pitch mark",
            local_point(i, 3.90, 0.34),
            (0.016, 0.015, 0.11),
            CHARCOAL,
            lit=True,
        )
        tick.rotation_euler.z = local
    color = STATIONS[idx] if role != 7 else AMBER
    marks["badge"] = local_point(-3.51, 3.88, 2.72)
    st.rod(
        "Survey position badge",
        marks["badge"],
        0.09,
        0.042,
        color,
        lit=True,
    )
    marks["axis"] = local_point(0, 3.90, 1.70)
    eye = local_point(0, -9, 1.7)
    look = local_point(0, 0, 1.7)
    return st.direct_panel(eye, look, 4.35, f"Silhouette station {role}"), marks


def frame_layout(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    st.bench(-7, 7, -8, 8, K)
    marks = {}
    marks["lo"] = peg(st, "Common blue corner", -6.8, -7.2, 0.045, BLUE)
    marks["hi"] = peg(st, "Common brass corner", 6.8, 7.2, 0.045, AMBER)
    for index, ((x, y), name, color, (a, b), angle) in enumerate(
        zip(CENTERS, "ABCD", COLORS, w["frames"], w["axes"], strict=True)
    ):
        st.text(name, p(x, y - 0.27, 0.08), 0.32, CHARCOAL)
        if role == 5:
            for axis, sgn, loc, dims in (
                ("x", -1, (x - a - 0.08, y), (0.16 * K, (2 * b + 0.24) * K, 0.09)),
                ("x", 1, (x + a + 0.08, y), (0.16 * K, (2 * b + 0.24) * K, 0.09)),
                ("y", -1, (x, y - b - 0.08), ((2 * a + 0.24) * K, 0.16 * K, 0.09)),
                ("y", 1, (x, y + b + 0.08), ((2 * a + 0.24) * K, 0.16 * K, 0.09)),
            ):
                st.box(
                    f"Actual inner frame {name} {axis} {sgn}",
                    p(*loc, 0.06),
                    dims,
                    (0.20, 0.29, 0.30),
                )
                delta = (sgn * a, 0) if axis == "x" else (0, sgn * b)
                marks[f"{name}-{axis}{sgn}"] = peg(
                    st, "Frame edge index", x + delta[0], y + delta[1], 0.13, color
                )
        else:
            direction = angle * pi / 4
            long = (cos(direction), sin(direction))
            segment = geometry.segment(
                p(x - long[0] * 1.2, y - long[1] * 1.2, 0.1)[:2],
                p(x + long[0] * 1.2, y + long[1] * 1.2, 0.1)[:2],
                0.066,
                0.026,
                st.surface(color),
            )
            segment.name = f"Rotated longitudinal key rail {name}"
            for key, i in (("lo", -1), ("hi", 1)):
                marks[f"{name}-{key}"] = peg(
                    st,
                    f"Indexed alignment cap {name} {key}",
                    x + i * long[0] * 1.2,
                    y + i * long[1] * 1.2,
                    0.089,
                    color,
                )
    return st.plan_camera(0, 0, 12.8, "Collar survey"), marks


def geometry_plot(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    st.bench(-5, 5, -5, 5, K)
    pts = {}
    for idx, angle in enumerate((0, pi / 2, pi / 4)):
        c = STATIONS[w["station_order"][idx]]
        x, y = 4 * cos(angle), 4 * sin(angle)
        geometry.segment((0, 0), (x * K, y * K), 0.026, 0.044, st.surface(c))
        pts[str(idx)] = peg(st, "Station's width reader orientation", x, y, 0.075, c)
    pts["pivot"] = peg(st, "Center of locked drum support", 0, 0, 0.073, AMBER)
    return st.plan_camera(0, 0, 8.7, "Three station bearings"), pts


def build(st: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    if role == 1:
        return geometry_plot(st, w, role)
    if role in (2, 3, 4, 7):
        return slice_photo(st, w, role)
    return frame_layout(st, w, role)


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
