"""Import and scale glTF assets and apply published surface textures."""

import json
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from spatial_benchmark.assets.specs import ModelPlacement, SurfaceFinish


def place_model(
    root: Path,
    asset: str,
    xy: tuple[float, float],
    limit: tuple[float, float, float],
    heading: float = 0.0,
) -> None:
    previous = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(root / asset / f"{asset}_2k.gltf"))
    imported = set(bpy.context.scene.objects) - previous
    roots = [obj for obj in imported if obj.parent not in imported]

    rotation = Matrix.Rotation(heading, 4, "Z")
    corners = [
        rotation @ obj.matrix_world @ Vector(corner)
        for obj in imported
        if obj.type == "MESH"
        for corner in obj.bound_box
    ]
    lower = Vector(tuple(min(point[axis] for point in corners) for axis in range(3)))
    upper = Vector(tuple(max(point[axis] for point in corners) for axis in range(3)))
    mid = (lower + upper) / 2
    mid.z = lower.z
    scale = min(max_extent / extent for max_extent, extent in zip(limit, upper - lower))
    transform = (
        Matrix.Translation(Vector((*xy, 0.002)) - scale * mid)
        @ Matrix.Scale(scale, 4)
        @ rotation
    )
    for obj in roots:
        obj.matrix_world = transform @ obj.matrix_world


def finish_surface(
    root: Path,
    asset: str,
    material: bpy.types.Material,
    size_m: float,
    color_mix: float,
) -> None:
    files = json.loads((root / "materials.json").read_text())[asset]
    tree = material.node_tree
    old = tree.nodes.get("Diffuse BSDF")
    shader = tree.nodes.new("ShaderNodeBsdfPrincipled")
    geometry = tree.nodes.new("ShaderNodeNewGeometry")
    mapping = tree.nodes.new("ShaderNodeVectorMath")
    mapping.operation = "SCALE"
    mapping.inputs["Scale"].default_value = 1 / size_m
    tree.links.new(geometry.outputs["Position"], mapping.inputs[0])

    diffuse = tree.nodes.new("ShaderNodeTexImage")
    diffuse.image = bpy.data.images.load(
        str(root / asset / files["Diffuse"]["path"]), check_existing=True
    )
    roughness = tree.nodes.new("ShaderNodeTexImage")
    roughness.image = bpy.data.images.load(
        str(root / asset / files["Rough"]["path"]), check_existing=True
    )
    roughness.image.colorspace_settings.name = "Non-Color"
    for texture in (diffuse, roughness):
        texture.projection = "BOX"
        texture.projection_blend = 0.08
        tree.links.new(mapping.outputs[0], texture.inputs["Vector"])

    tint = tree.nodes.new("ShaderNodeMixRGB")
    tint.inputs[0].default_value = color_mix
    tint.inputs[1].default_value = old.inputs["Color"].default_value
    tree.links.new(diffuse.outputs["Color"], tint.inputs[2])
    tree.links.new(tint.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(roughness.outputs["Color"], shader.inputs["Roughness"])
    tree.links.new(shader.outputs[0], tree.nodes.get("Material Output").inputs[0])
    tree.nodes.remove(old)


def place_furnishing(root: Path, placement: ModelPlacement) -> None:
    place_model(
        root, placement.asset, placement.xy, placement.bounds, placement.heading
    )


def apply_finishes(
    root: Path,
    materials: dict[str, bpy.types.Material],
    finishes: tuple[SurfaceFinish, ...],
) -> None:
    for finish in finishes:
        finish_surface(
            root, finish.asset, materials[finish.slot], finish.size_m, finish.color_mix
        )
