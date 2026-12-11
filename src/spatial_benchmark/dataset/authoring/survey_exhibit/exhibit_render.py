"""Native CPU Blender renderer for measured physical survey exhibits."""

from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as blender
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .exhibit import Color


def linear(channel: int) -> float:
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def appearance(
    stash: dict[tuple[Color, bool], Material], color: Color, *, emission: bool = False
) -> Material:
    token = color, emission
    if token not in stash:
        stash[token] = blender.material(
            str(color),
            tuple(map(linear, color)),
            shader="emission" if emission else "diffuse",
        )
    return stash[token]


def part(
    outline: Record,
    center_x: float,
    stash: dict[tuple[Color, bool], Material],
) -> None:
    role = outline["shape"]
    color = tuple(outline["color"])
    material = appearance(stash, color, emission=role == "stud")
    if role == "strip":
        x0, y0 = outline["a"]
        x1, y1 = outline["b"]
        blender.segment(
            (center_x + x0, y0),
            (center_x + x1, y1),
            outline["z"],
            outline["width"],
            material,
            flush=outline.get("flush", False),
        )
        return
    x, y = outline["xy"]
    if role == "box":
        cube(
            "Survey fixture",
            (center_x + x, y, outline["z"]),
            (*outline["size"], outline["depth"]),
            material,
            0.025,
        )
    elif role in ("disk", "stud"):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=outline["radius"],
            depth=0.045,
            location=(center_x + x, y, outline["z"]),
        )
        bpy.context.object.name = "Inset survey stud"
        bpy.context.object.data.materials.append(material)
    elif role == "label":
        chart = bpy.data.curves.new("Engraved stencil", "FONT")
        chart.body = outline["text"]
        chart.align_x = "CENTER"
        chart.align_y = "CENTER"
        chart.size = outline["size"]
        chart.extrude = 0.001
        label = bpy.data.objects.new("Stencil", chart)
        label.location = (center_x + x, y, outline.get("z", 0.32))
        label.data.materials.append(material)
        bpy.context.collection.objects.link(label)


def small_props(
    center_x: float,
    width: float,
    height: float,
    rng: Random,
    stash: dict[tuple[Color, bool], Material],
) -> None:
    for index, (x, y) in enumerate(
        ((-width * 0.49, -height * 0.46), (width * 0.48, height * 0.44))
    ):
        for offset in range(3):
            color = ((138, 106, 70), (96, 107, 112), (91, 110, 89))[
                (offset + index) % 3
            ]
            material = appearance(stash, color)
            angle = rng.random() * pi
            obj = cube(
                "Workshop offcut",
                (
                    center_x + x + offset * 0.13 * cos(angle),
                    y + offset * 0.13 * sin(angle),
                    0.28 + offset * 0.08,
                ),
                (0.41, 0.18 + 0.08 * offset, 0.13),
                material,
                0.018,
            )
            obj.rotation_euler.z = angle


def make_world(config: Record, preset: RenderPreset, variant: str) -> Scene:
    scene = blender.scene()
    blender.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    light = scene.world.node_tree.nodes["Background"]
    light.inputs["Color"].default_value = (0.8, 0.84, 0.9, 1)
    light.inputs["Strength"].default_value = 0.45

    stash = {}
    wood = appearance(stash, (143, 114, 83))
    metal = appearance(stash, (76, 97, 103))
    board = appearance(stash, (181, 178, 157))
    plates = config["worlds"][variant]["plates"]
    for role, spec in enumerate(plates, 1):
        x = role * 24.0
        width, height = spec["width"], spec["height"]
        cube(
            "Surrounding worktop",
            (x, 0, -0.55),
            (width + 4, height + 4, 0.82),
            wood,
            0.09,
        )
        cube("Survey fixture bed", (x, 0, -0.06), (width, height, 0.35), metal, 0.11)
        cube(
            "Survey working surface",
            (x, 0, 0.06),
            (width - 0.3, height - 0.3, 0.17),
            board,
            0.065,
        )
        for shape in spec["shapes"]:
            part(shape, x, stash)
        if preset.background_clutter:
            small_props(x, width, height, Random(19 + role), stash)
        area((x - 3, -2.5, 7.0), 6.0, 1100)
        area((x + 3, 1.5, 5.5), 4.0, 750)

        obj = blender.overhead(
            0, max(width + 0.7, (height + 0.7) * preset.width / preset.height)
        )
        obj.location = (x, 0, 18)
        obj.name = f"Survey plate {role}"
        obj.data.clip_end = 35
    return scene


def pixel(
    scene: Scene, camera: Object, point: tuple[float, float, float]
) -> list[float]:
    xy = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(xy.x * scene.render.resolution_x, 4),
        round((1 - xy.y) * scene.render.resolution_y, 4),
    ]


def session(
    config: Record, _request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    last = ""
    scene = None

    def prepare(capture: Capture) -> Scene:
        nonlocal last, scene
        if last != capture.variant:
            scene = make_world(config, preset, capture.variant)
            last = capture.variant
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role = capture.view.id
        plate = config["worlds"][capture.variant]["plates"][role - 1]
        centers = {}
        for key, info in plate["clues"].items():
            x, y = info["xy"]
            z = info["z"] + 0.0225
            center = pixel(scene, camera, (x + 24 * role, y, z))
            offset = pixel(scene, camera, (x + 24 * role + info["radius"], y, z))
            centers[key] = {"center": center, "radius": offset[0] - center[0]}
        return {
            "title": plate["title"],
            "projection": camera.data.type,
            "marks": centers,
        }

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored": config,
            **{
                variant: {"answer": world["answer"], "witness": world["witness"]}
                for variant, world in config["worlds"].items()
            },
            "captures": [
                {
                    "variant": shot.capture.variant,
                    "view": shot.capture.view.id,
                    "path": str(shot.capture.relative_path),
                    "sha256": shot.sha256,
                    "findings": shot.findings,
                }
                for shot in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
