"""Use a finite physical Blender area emitter to expose the calibration umbra."""

from math import pi
import bpy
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

Z = 1.60


def xyz(x: float, y: float, z: float) -> P3:
    return K * x, K * y, z


def capture_mark(
    studio: Studio, key: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    point = xyz(x, y, 0.09)
    studio.rod(key, point, 0.069, 0.042, color, lit=True)
    return point


def shutter(
    studio: Studio, x: float, lo: float, hi: float, color: tuple[float, float, float]
) -> None:
    studio.box(
        "Opaque continuous vane",
        xyz(x, (lo + hi) / 2, 1.35),
        (0.009, K * (hi - lo), 2.7),
        (0.14, 0.23, 0.25),
    )
    for name, y in (("lower", lo), ("upper", hi)):
        studio.rod(
            f"Visible vane end {name}", xyz(x, y, 2.73), 0.054, 0.065, color, lit=True
        )


def wall(studio: Studio, world: Record) -> tuple[Object, dict[str, P3]]:
    scene = studio.scene
    scene.cycles.samples = 112
    scene.cycles.diffuse_bounces = 0
    scene.cycles.max_bounces = 1
    scene.world.color = (0.0015, 0.0015, 0.0015)
    x = world["wall"]
    studio.box(
        "Matte receiver",
        xyz(x + 0.05, 0, 1.80),
        (0.10 * K, 16 * K, 3.70),
        (0.63, 0.60, 0.52),
    )
    studio.box(
        "Blue registration line",
        xyz(x - 0.025, 0, 0.41),
        (0.017, 0.014, 0.29),
        BLUE,
        lit=True,
    )
    for y in range(-7, 8):
        studio.box(
            f"Receiver pitch at {y}",
            xyz(x - 0.029, y, 0.21),
            (0.018, 0.014, 0.12),
            CHARCOAL,
            lit=True,
        )
    points = {}
    for name, y, color in (("lo", -6, BLUE), ("hi", 6, AMBER)):
        points[name] = xyz(x, y, 0.41)
        studio.rod(name, points[name], 0.08, 0.025, color, wall=True, lit=True)
    pos, ends = world["calibration"]
    low, high = ends
    # Dark cutoff is the genuine ray shadow, produced by the area emitter
    # and the same opaque mesh used by the registered calibration image.
    studio.box(
        "Calibration shutter in the live test",
        xyz(pos, (low + high) / 2, Z),
        (0.009, K * (high - low), 2.06),
        CHARCOAL,
    )
    low_source, high_source = world["source"]
    bpy.ops.object.light_add(
        type="AREA", location=xyz(0, (low_source + high_source) / 2, Z)
    )
    emitter = bpy.context.object
    emitter.name = "Line source with narrow physical width"
    emitter.rotation_euler.y = -pi / 2
    emitter.data.shape = "RECTANGLE"
    emitter.data.size = 0.003
    emitter.data.size_y = K * (high_source - low_source)
    emitter.data.energy = 520
    points["emitter"] = tuple(emitter.location)
    points["readrow"] = xyz(x, 0, Z)
    return studio.wall_camera(
        x * K, 0, 1.85, 10.2, "Actual area-light wall exposure"
    ), points


def scene_for(studio: Studio, world: Record, role: int) -> tuple[Object, dict[str, P3]]:
    if role == 2:
        return wall(studio, world)

    studio.bench(-1, 8, -3, 3, K)
    points = {
        "lo": capture_mark(studio, "Blue lower signed register", 0, -2, BLUE),
        "hi": capture_mark(studio, "Brass higher signed register", 7, 2, AMBER),
    }
    if role == 1:
        studio.box(
            "Opaque lamp hutch",
            xyz(0, 0, 0.38),
            (0.40, 3.5 * K, 0.75),
            (0.28, 0.30, 0.31),
        )
        studio.box(
            "Receiver visible bottom plate",
            xyz(world["wall"], 0, 0.10),
            (0.09, 3.3, 0.18),
            (0.25, 0.31, 0.27),
        )
        x, (low, high) = world["calibration"]
        points["wall"] = capture_mark(
            studio, "Receiving wall origin", world["wall"], 1.9, AMBER
        )
        shutter(studio, x, low, high, TEAL)
        points["begin"] = xyz(x, low, 2.73)
        points["end"] = xyz(x, high, 2.73)
    elif role in (3, 4, 6):
        index = 0 if role in (3, 6) else 1
        x, (low, high) = world["shutters"][index]
        if role == 6:
            low, high = -1.25, 0.87
        color = TEAL if role == 3 else RUST if role == 4 else AMBER
        shutter(studio, x, low, high, color)
        points["begin"], points["end"] = xyz(x, low, 2.73), xyz(x, high, 2.73)
        stud_y = -1.75 if role != 6 else 1.6
        capture_mark(
            studio,
            "Installed longitudinal key"
            if role != 6
            else "Older keyed mounting bracket",
            x,
            stud_y,
            color,
        )
        studio.text(
            "SPARE" if role == 6 else ("I" if role == 3 else "II"),
            xyz(x, stud_y - 0.3, 0.11),
            0.15,
            CHARCOAL,
        )
    else:
        for (x, y), key, color in zip(
            world["markers"], "ABCD", (TEAL, RUST, PURPLE, AMBER), strict=True
        ):
            points[key] = xyz(x, y, 0.063)
            studio.plan_label(key, points[key], 0.102, color)
    return studio.plan_camera(
        3.55 * K, 0, 10.2 * K, f"Registered fixture survey {role}"
    ), points


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        scene_for,
        {k: answer(plan["worlds"][k]) for k in ("base", "twin")},
    )
