"""Machined dark covers, visible rectangular cuts, and two indexed rulers."""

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
    return x * K, y, z


def strip(studio: Studio, cx: float, span: float) -> None:
    studio.box(
        "Black underlay", (cx * K, 0, 0.005), (span * K, 1.10, 0.08), (0.06, 0.07, 0.08)
    )
    studio.box(
        "Brushed fixture base",
        (cx * K, 0.0, -0.085),
        (span * K + 0.23, 1.42, 0.105),
        (0.35, 0.31, 0.24),
    )
    studio.box(
        "Pale workbench",
        (cx * K, 0, -0.14),
        (span * K + 1.0, 2.15, 0.09),
        (0.45, 0.39, 0.30),
    )
    if studio.dressed:
        studio.box(
            "Spare socket insert",
            (cx * K - 0.6, -0.88, 0.02),
            (0.28, 0.22, 0.17),
            (0.21, 0.27, 0.20),
        )
        studio.rod(
            "Spare copper washer", (cx * K + 0.35, 0.84, 0.02), 0.10, 0.040, AMBER
        )


def point(
    studio: Studio, name: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    location = p(x, y, 0.18)
    studio.rod(name, location, 0.078, 0.056, color, lit=True)
    return location


def ticks(studio: Studio, low: int, high: int, y: float, zero: int) -> None:
    for i in range(low, high + 1):
        studio.box(
            f"Index pitch {i}",
            p(i, y, 0.054),
            (0.015, 0.14 if i % 5 == 0 else 0.095, 0.012),
            BLUE if i == zero else (0.70, 0.74, 0.69),
            lit=True,
        )
    point(studio, "Long brass home registration", zero, -0.47, AMBER)


def create(studio: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    from spatial_benchmark.blender.objects import area

    area((1.45, 0, 5), 4.4, 740)
    marks: dict[str, P3] = {}
    if role in (1, 2, 6):
        period = 4 if role == 1 else 5
        phase = w["shift"] % period if role != 6 else 3
        color = RUST if role == 1 else TEAL if role == 2 else AMBER
        strip(studio, 0, 23)
        ticks(studio, -10, 10, -0.29, 0)
        studio.box(
            "Installed repeat strip",
            p(0, 0.18, 0.07),
            (22 * K, 0.34, 0.15),
            (0.32, 0.37, 0.39),
        )
        for idx in range(-10, 11):
            if idx % period == phase:
                marks[f"repeat-{idx}"] = point(
                    studio, f"Raised periodic tooth {idx}", idx, 0.23, color
                )
        marks["a"] = point(studio, "Fixed blue negative reference", -9, -0.43, BLUE)
        marks["b"] = point(studio, "Fixed amber positive reference", 9, -0.43, AMBER)
        studio.text(
            "SPARE" if role == 6 else "HOME", p(0, -0.77, 0.055), 0.145, CHARCOAL
        )
        if role != 6:
            studio.box(
                "Flush installation clamp",
                p(-9.8, 0.46, 0.11),
                (0.17, 0.20, 0.15),
                color,
            )
        return studio.plan_camera(0, 0, 5.9, "Repeat port"), marks

    low, high = (
        (-14, 20)
        if role == 4
        else (0, 40)
        if role == 3 and w["rail"][1] > 19
        else (0, 20)
    )
    mid = (low + high) / 2
    strip(studio, mid, high - low + 1)
    ticks(studio, low, high, -0.40, 0)
    marks["a"] = point(studio, "Fixed low scale reference", low, -0.49, BLUE)
    marks["b"] = point(studio, "Fixed high scale reference", high, -0.49, AMBER)
    if role == 3:
        studio.box(
            "Continuous indexed rail",
            p((w["rail"][0] + w["rail"][1]) / 2, 0.11, 0.09),
            ((w["rail"][1] - w["rail"][0]) * K, 0.18, 0.12),
            (0.19, 0.31, 0.32),
        )
        for key, index, color in zip(
            ("start", "end"), w["rail"], (TEAL, RUST), strict=True
        ):
            studio.box(
                f"End stop {key}", p(index, 0.10, 0.11), (0.10, 0.24, 0.16), color
            )
            marks[key] = point(studio, f"Locking index {key}", index, 0.19, color)
    elif role == 4:
        edges = [
            low - 0.2,
            *[e for x in w["cutouts"] for e in (x - 0.29, x + 0.29)],
            high + 0.2,
        ]
        for edge, right in zip(edges[::2], edges[1::2], strict=True):
            studio.box(
                "Brushed removable cover strip",
                p((edge + right) / 2, 0.12, 0.08),
                ((right - edge) * K, 0.50, 0.14),
                (0.44, 0.49, 0.48),
            )
        studio.box(
            "Cover's fixed support web",
            p(mid, 0.40, 0.08),
            ((high - low + 0.4) * K, 0.09, 0.14),
            (0.44, 0.49, 0.48),
        )
        for index in w["cutouts"]:
            marks[f"cut-{index}"] = point(
                studio, f"Jamb registration {index}", index, 0.43, TEAL
            )
    elif role == 5:
        for key, col, color in zip(
            "ABCD", w["guides"], (TEAL, RUST, PURPLE, AMBER), strict=True
        ):
            marks[key] = point(studio, f"Physical guide {key}", col, 0.03, color)
            studio.rod(
                f"Open throat {key}",
                p(col, 0.03, 0.209),
                0.029,
                0.006,
                CHARCOAL,
                lit=True,
            )
            studio.text(key, p(col, 0.31, 0.059), 0.155, (0.79, 0.80, 0.79))
    studio.text("HOME", p(0, -0.76, 0.052), 0.145, CHARCOAL)
    return studio.plan_camera(
        mid * K, 0, (high - low) * K + 1.05, f"Fixture {role}"
    ), marks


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
