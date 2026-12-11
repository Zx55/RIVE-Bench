"""Dressed optical survey with real point-light shadows on its receiver."""

import bpy
from bpy.types import Object
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from .layout import PLAN_SCALE as K, RECEIVER_X, answer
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

Z = 1.58


def create(studio: Studio, world: Record, role: int) -> tuple[Object, dict[str, P3]]:
    def p(x: float, y: float, z: float) -> P3:
        return x * K, y * K, z

    wall_x = RECEIVER_X * K
    marks: dict[str, P3] = {}

    if role in (1, 4, 5):
        studio.bench(-1, 13, -5, 5, K)
        for x, y, key, color in ((0, -4, "low", BLUE), (12, 4, "high", AMBER)):
            marks[key] = p(x, y, 0.036)
            studio.rod(
                f"Registered {key} fiducial", marks[key], 0.11, 0.034, color, lit=True
            )
        studio.box(
            "Slate receiver edge",
            p(12, 0, 0.15),
            (0.055, 9 * K, 0.28),
            (0.34, 0.30, 0.23),
        )
        marks["high"] = p(12, 4, 0.31)
        studio.rod(
            "Brass receiver floor datum", marks["high"], 0.11, 0.034, AMBER, lit=True
        )
        if role == 1:
            studio.box(
                "Lamp traverse rail", p(0, 0, 0.03), (0.15, 8 * K, 0.11), CHARCOAL
            )
            for key, y, color in zip(
                ("teal", "rust"), world["lamp_y"], (TEAL, RUST), strict=True
            ):
                marks[key] = p(0, y, 0.08)
                studio.rod(
                    f"Keyed {key} lamp stop", marks[key], 0.125, 0.09, color, lit=True
                )
        elif role == 4:
            for (x, y), name, color in zip(
                world["sockets"],
                "ABCDS",
                (TEAL, RUST, PURPLE, AMBER, BONE),
                strict=True,
            ):
                marks[name] = p(x, y, 0.052)
                if name == "S":
                    studio.rod(
                        "Striped comparison socket",
                        marks[name],
                        0.13,
                        0.075,
                        BONE,
                        lit=True,
                    )
                    tx, ty, tz = marks[name]
                    studio.text("///", (tx, ty, tz + 0.043), 0.18, CHARCOAL)
                else:
                    studio.plan_label(name, marks[name], 0.13, color)
        else:
            studio.box(
                "Spare pine mount",
                p(6.6, 0, 0.16),
                (1.65, 1.23, 0.25),
                (0.37, 0.22, 0.10),
            )
            studio.box(
                "Spare square finial", p(6.7, 0, 0.51), (0.42, 0.42, 0.25), CHARCOAL
            )
            studio.rod(
                "Spare mounting marker", p(5.8, 0.7, 0.33), 0.12, 0.04, PURPLE, lit=True
            )
        return studio.plan_camera(6 * K, 0, 15.2 * K, f"Floor survey {role}"), marks

    lamp_index = role - 2
    source_y = world["lamp_y"][lamp_index]
    hx, hy = world["finial"]
    projection_y = source_y + (hy - source_y) * RECEIVER_X / hx
    scene = studio.scene
    scene.world.color = (0.008, 0.009, 0.01)
    scene.cycles.max_bounces = 1
    scene.cycles.diffuse_bounces = 1
    skin = (0.63, 0.60, 0.50)
    studio.box(
        "Matte receiver wall", (wall_x + 0.041, 0, 1.93), (0.082, 19 * K, 4.02), skin
    )
    studio.box(
        "Lower brass wall trim",
        (wall_x - 0.025, 0, 0.10),
        (0.065, 19 * K, 0.06),
        (0.29, 0.21, 0.12),
    )
    studio.box(
        "Upper frame",
        (wall_x - 0.014, 0, 3.9),
        (0.13, 19 * K, 0.11),
        (0.30, 0.25, 0.18),
    )
    studio.box(
        "Registered blue zero datum",
        (wall_x - 0.021, 0, 1.95),
        (0.016, 0.017, 3.85),
        BLUE,
        lit=True,
    )
    for tick in range(-9, 10):
        studio.box(
            f"Receiver tick {tick}",
            p(12, tick, 0.22),
            (0.026, 0.016, 0.095 if tick % 2 else 0.16),
            CHARCOAL,
        )
    for key, y, color in (("low", -4, BLUE), ("high", 4, AMBER)):
        marks[key] = p(12, y, 2.85)
        studio.rod(
            f"Receiver {key} register",
            marks[key],
            0.10,
            0.025,
            color,
            wall=True,
            lit=True,
        )
    studio.rod(
        "Active stop identity on receiver header",
        p(12, 6.4, 3.30),
        0.13,
        0.03,
        (TEAL, RUST)[lamp_index],
        wall=True,
        lit=True,
    )
    caster = studio.rod(
        "Planar circular finial",
        p(hx, hy, Z),
        0.26 * hx / 6,
        0.007,
        CHARCOAL,
        wall=True,
    )
    # The very thin front/back extent bounds the center projection error.
    studio.box(
        "Round finial's narrow post",
        p(hx, hy, Z / 2 - 0.02),
        (0.045, 0.044 * hx / 6, Z - 0.05),
        CHARCOAL,
    )
    studio.box(
        "Stationary square plate in receiver",
        p(12, 7.4, 1.77),
        (0.025, 0.50, 0.54),
        CHARCOAL,
    )
    bpy.ops.object.light_add(type="POINT", location=p(0, source_y, Z))
    lamp = bpy.context.object
    lamp.name = "Active point emitter"
    lamp.data.energy = 4800
    lamp.data.shadow_soft_size = 0.006
    marks["shadow"] = p(12, projection_y, Z)
    marks["key"] = p(12, 6.4, 3.3)
    marks["emitter"] = tuple(lamp.location)
    marks["finial"] = tuple(caster.location)
    return studio.wall_camera(wall_x, 0, 1.93, 10.5, "Receiver projection"), marks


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
