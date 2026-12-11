"""Render registered cameras around tangible fixtures and rooms."""

from math import pi
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from mathutils import Vector

from spatial_benchmark.blender import geometry as blender
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.service_scene import Color
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit_render import (
    linear,
    pixel,
)
from spatial_benchmark.dataset.case import RenderPreset


def surface(
    colors: dict[tuple[Color, bool], Material],
    color: Color,
    bright: bool = False,
) -> Material:
    key = color, bright
    if key not in colors:
        colors[key] = blender.material(
            str(color),
            tuple(map(linear, color)),
            shader="emission" if bright else "diffuse",
        )
    return colors[key]


def part(
    spec: Record,
    colors: dict[tuple[Color, bool], Material],
    dressed: bool,
) -> None:
    kind = spec["kind"]
    if kind == "clutter" and not dressed:
        return
    if kind == "lamp":
        area(spec["point"], spec["radius"], spec["energy"])
        lamp = bpy.context.object
        lamp.rotation_euler = (
            (Vector(spec["target"]) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
        return
    mat = surface(colors, tuple(spec["color"]), kind == "mark")
    if kind in {"box", "clutter"}:
        cube(spec.get("name", "Stored crate"), spec["point"], spec["size"], mat, 0.026)
        if kind == "clutter":
            x, y, z = spec["point"]
            sx, sy, sz = spec["size"]
            darker = tuple(round(value * 0.63) for value in spec["color"])
            band = surface(colors, darker)
            for side in (-1, 1):
                cube(
                    "Crate brace",
                    (x + side * sx * 0.30, y - sy / 2, z),
                    (0.055, 0.025, sz),
                    band,
                    0.008,
                )
    elif kind == "beam":
        a, b = (Vector(spec[key]) for key in ("start", "end"))
        direction = b - a
        item = cube(
            spec["name"],
            tuple((a + b) / 2),
            (spec["width"], spec["width"], direction.length),
            mat,
            0.01,
        )
        item.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    elif kind in {"cylinder", "mark"}:
        item = cylinder(
            spec["name"], spec["point"], spec["radius"], spec.get("height", 0.023), mat
        )
        if spec.get("face") in {"front", "back"}:
            item.rotation_euler.x = pi / 2
    elif kind == "text":
        curve = bpy.data.curves.new("Fixture lettering", "FONT")
        curve.body = spec["text"]
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = spec["size"]
        lettering = bpy.data.objects.new("Fixture lettering", curve)
        lettering.location = spec["point"]
        if spec["face"] == "front":
            lettering.rotation_euler.x = pi / 2
        lettering.data.materials.append(mat)
        bpy.context.collection.objects.link(lettering)


def session(config: Record, preset: RenderPreset) -> CaptureSession:
    state = None
    previous = None

    def prepare(capture: Capture) -> Scene:
        nonlocal state, previous

        variant = capture.variant
        scene_data = config["worlds"][variant]
        if previous != variant:
            state = blender.scene()
            blender.configure_render(
                state, preset.width, preset.height, preset.threads, preset.samples
            )
            state.view_settings.view_transform = "Standard"
            state.view_settings.look = "None"
            state.render.image_settings.color_mode = "RGB"
            state.world.use_nodes = True
            background = state.world.node_tree.nodes["Background"]
            background.inputs["Color"].default_value = (0.86, 0.91, 1.0, 1.0)
            ambient, fill = scene_data.get("lighting", (0.66, 550))
            background.inputs["Strength"].default_value = ambient
            colors = {}
            for obj in scene_data["solids"]:
                part(obj, colors, preset.background_clutter)
            for i, shot in enumerate(scene_data["shots"], 1):
                camera = blender.perspective(shot["eye"], shot["target"], 45)
                camera.data.type = "ORTHO"
                camera.data.ortho_scale = shot["width"]
                camera.name = f"Camera {i}"
                if "yaw" in shot:
                    camera.rotation_euler.z += shot["yaw"]
                if shot["ceiling"] is not None:
                    camera.data.clip_start = shot["ceiling"]
                x, y, _ = shot["target"]
                area((x + 1, y - 2, 8), 5, fill)
            previous = variant
        assert state is not None
        shot = scene_data["shots"][capture.view.id - 1]
        state.render.resolution_y = shot.get("height_pixels", preset.height)
        return state

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        row = config["worlds"][capture.variant]
        shot = row["shots"][capture.view.id - 1]
        marks = {}
        for name in shot["keys"]:
            spec = row["marks"][name]
            x, y, z = spec["point"]
            if spec["face"] in {"front", "back"}:
                origin = (x, y + (0.0115 if spec["face"] == "back" else -0.0115), z)
            else:
                origin = (x, y, z + 0.0115)
            center = pixel(scene, camera, origin)
            wide = pixel(scene, camera, (origin[0] + spec["radius"], *origin[1:]))
            marks[name] = {"center": center, "radius": max(6, abs(wide[0] - center[0]))}
        return {"marks": marks}

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored": config,
            **{
                key: {part: row[part] for part in ("answer", "witness")}
                for key, row in config["worlds"].items()
            },
            "captures": [
                {
                    "variant": shot.capture.variant,
                    "view": shot.capture.view.id,
                    "sha256": shot.sha256,
                    "findings": shot.findings,
                }
                for shot in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
