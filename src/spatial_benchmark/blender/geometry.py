"""Shared rendering and projection helpers."""

from math import atan2
from pathlib import Path

import bpy
from mathutils import Vector

WIDTH, HEIGHT = 512, 320


def scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = bpy.context.scene
    result.world = bpy.data.worlds.new("Black environment")
    result.world.color = (0, 0, 0)
    result.render.engine = "CYCLES"
    result.cycles.device = "CPU"
    result.cycles.samples = 16
    result.cycles.seed = 41
    result.cycles.use_adaptive_sampling = False
    result.render.threads_mode = "FIXED"
    result.render.threads = 8
    result.render.resolution_x = WIDTH
    result.render.resolution_y = HEIGHT
    result.render.resolution_percentage = 100
    result.render.image_settings.file_format = "PNG"
    result.render.dither_intensity = 0
    result.view_settings.view_transform = "Standard"
    return result


def configure_render(
    scene: bpy.types.Scene, width: int, height: int, threads: int, samples: int
) -> None:
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.threads = threads
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"


def material(
    name: str, color: tuple[float, float, float], *, shader: str = "emission"
) -> bpy.types.Material:
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    tree = result.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    if shader == "mirror":
        node = tree.nodes.new("ShaderNodeBsdfGlossy")
        node.inputs["Roughness"].default_value = 0
    elif shader == "diffuse":
        node = tree.nodes.new("ShaderNodeBsdfDiffuse")
    else:
        result.cycles.emission_sampling = "NONE"
        node = tree.nodes.new("ShaderNodeEmission")
    node.inputs["Color"].default_value = (*color, 1)
    tree.links.new(node.outputs[0], output.inputs[0])
    return result


def block(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    surface: bpy.types.Material,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    obj.data.materials.append(surface)
    return obj


def segment(
    point1: tuple[float, float],
    point2: tuple[float, float],
    height: float,
    width: float,
    surface: bpy.types.Material,
    *,
    flush: bool = False,
) -> bpy.types.Object:
    """Draw a strip with either square marker caps or exact geometric ends."""
    a, b = Vector(point1), Vector(point2)
    mid, delta = (a + b) / 2, b - a
    length = delta.length if flush else delta.length + width
    strip = block(
        "Painted strip",
        (mid.x, mid.y, height),
        (length, width, 0.008),
        surface,
    )
    strip.rotation_euler.z = atan2(delta.y, delta.x)
    return strip


def perspective(
    location: tuple[float, float, float],
    look_at: tuple[float, float, float],
    lens: float,
) -> bpy.types.Object:
    bpy.ops.object.camera_add(location=location)
    obj = bpy.context.object
    obj.rotation_euler = (
        (Vector(look_at) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )
    obj.data.lens = lens
    return obj


def overhead(center_y: float, width_m: float) -> bpy.types.Object:
    bpy.ops.object.camera_add(location=(0, center_y, 9))
    obj = bpy.context.object
    obj.rotation_euler = (0, 0, 0)
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = width_m
    return obj


def render(state: bpy.types.Scene, camera: bpy.types.Object, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state.camera = camera
    state.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
