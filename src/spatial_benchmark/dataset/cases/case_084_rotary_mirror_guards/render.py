"""Physical guard posts, calibrated home exposure, and signed hinge marks."""

from math import atan, pi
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
from .layout import K, answer


def xyz(x: float, y: float, z: float) -> P3:
    return K * x, K * y, z


def mark(
    studio: Studio, name: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    point = xyz(x, y, 0.07)
    studio.rod(name, point, 0.094, 0.07, color, lit=True)
    return point


def create(studio: Studio, world: Record, role: int) -> tuple[Object, dict[str, P3]]:
    points: dict[str, P3] = {}
    if role in (1, 2):
        studio.bench(-2, 8, -3, 3, K)
        for key, p, color in zip(
            ("lo", "hi"), ((-1, -2), (7, 2)), (BLUE, AMBER), strict=True
        ):
            points[key] = mark(studio, key, *p, color)
        points["pivot"] = xyz(0, 0, 0.38)
        studio.rod("Brass hinge kingpin", points["pivot"], 0.085, 0.05, AMBER, lit=True)
        mirror = studio.box(
            "Beveled plane-mirror holder",
            xyz(0, 0, 0.16),
            (0.12, 0.63, 0.24),
            (0.26, 0.29, 0.31),
        )
        mirror.rotation_euler.z = -pi / 4 + atan(world["baseline"]) / 2
        if role == 1:
            studio.box(
                "Fixed emitter",
                xyz(0, -2, 0.075),
                (0.29, 0.56, 0.16),
                (0.12, 0.20, 0.21),
            )
            studio.rod(
                "Emitter's optic", xyz(0, -1.5, 0.10), 0.08, 0.08, TEAL, lit=True
            )
            studio.box(
                "Old exposure card in its keyed track",
                xyz(2, 0, 0.02),
                (0.105, 2 * K, 0.04),
                (0.72, 0.63, 0.48),
            )
            points["spot"] = mark(
                studio,
                "Current reflected ray's recorded center",
                2,
                2 * world["baseline"],
                RUST,
            )
            # The physical film marks the intersection obtained from the
            # fixed source, plane mirror, and the witness card at x=2.
            studio.text("HOME", (0, -0.32, 0.12), 0.14, CHARCOAL)
            studio.text("CARD", (2 * K, -0.78, 0.06), 0.13, CHARCOAL)
        else:
            for key, stop, radius, color in zip(
                "ABCD",
                world["stops"],
                (6.8, 4.3, 4.3, 6.8),
                (RUST, TEAL, PURPLE, BLUE),
                strict=True,
            ):
                y = radius * stop
                points[key] = mark(studio, f"Detent {key}", radius, y, color)
                stroke = geometry.segment(
                    (0, 0),
                    (radius * K, y * K),
                    0.017,
                    0.015,
                    studio.surface((0.19, 0.21, 0.22)),
                )
                stroke.name = f"Engraved radial notch {key}"
                studio.text(
                    key,
                    xyz(radius, y + 0.40 if stop > 0 else y - 0.40, 0.053),
                    0.17,
                    CHARCOAL,
                )
            mark(studio, "Home detent", 5.2, 0, AMBER)
            studio.text("HOME", xyz(5.2, -0.26, 0.065), 0.13, CHARCOAL)
        return studio.plan_camera(
            3 * K, 0, 11.2 * K, f"Mirror bench role {role}"
        ), points

    axis = 4 if role in (3, 5) else 8
    spans = world["guards"][0 if role in (3, 5) else 1]
    if role == 5:
        spans = [[-2.8, -0.55], [0.55, 2.85]]
    studio.bench(axis - 4, axis + 3, -7, 7, K)
    points["lo"] = mark(studio, "Blue signed ruler mark", axis - 1, -6, BLUE)
    points["hi"] = mark(studio, "Brass signed ruler mark", axis + 1, 6, AMBER)
    cap_color = TEAL if role == 3 else RUST if role == 4 else AMBER
    ends = [-6.15, *[point for slot in spans for point in slot], 6.15]
    for lo, hi in zip(ends[::2], ends[1::2], strict=True):
        studio.box(
            "Opaque guard panel",
            xyz(axis, (lo + hi) / 2, 0.45),
            (0.14, (hi - lo) * K, 0.9),
            (0.16, 0.24, 0.26),
        )
    for idx, p in enumerate(ends[1:-1]):
        points[str(idx)] = mark(studio, f"Gauge head on jamb {idx}", axis, p, cap_color)
    studio.text(
        "SPARE" if role == 5 else str(axis), xyz(axis - 1, -5.3, 0.06), 0.24, CHARCOAL
    )
    mark(
        studio,
        "Installed slotted mounting pin" if role != 5 else "Spare yellow mounting pin",
        axis,
        -6.1,
        cap_color,
    )
    cam = studio.plan_camera(axis * K, 0, 14.4 * K, f"Guard {role}")
    cam.rotation_euler.z = pi / 2
    return cam, points


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        create,
        {variant: answer(plan["worlds"][variant]) for variant in ("base", "twin")},
    )
