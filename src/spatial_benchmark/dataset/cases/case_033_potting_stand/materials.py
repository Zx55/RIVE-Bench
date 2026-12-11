"""Surface finishes for the potting station and damp contact traces."""

from collections.abc import Mapping

import bpy

Material = bpy.types.Material
RGB = tuple[float, float, float]


def finish(name: str, rgb: RGB, roughness: float, metallic: float = 0) -> Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    node = material.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    return material


def grain(material: Material, stretch: RGB, low: RGB, high: RGB) -> None:
    tree = material.node_tree
    coordinates = tree.nodes.new("ShaderNodeNewGeometry")
    scale = tree.nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = stretch
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5
    noise.inputs["Detail"].default_value = 2.2
    tones = tree.nodes.new("ShaderNodeValToRGB")
    tones.color_ramp.elements[0].position = 0.23
    tones.color_ramp.elements[1].position = 0.79
    tones.color_ramp.elements[0].color = (*low, 1)
    tones.color_ramp.elements[1].color = (*high, 1)
    tree.links.new(coordinates.outputs["Position"], scale.inputs[0])
    tree.links.new(scale.outputs[0], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], tones.inputs[0])
    tree.links.new(
        tones.outputs["Color"], tree.nodes.get("Principled BSDF").inputs["Base Color"]
    )


def board(name: str, factor: float, wet: bool = False) -> Material:
    base = (0.30 * factor, 0.18 * factor, 0.095 * factor)
    material = finish(name, base, 0.78 if wet else 0.62)
    grain(
        material,
        (1.6, 71, 18),
        tuple(value * 0.66 for value in base),
        tuple(value * 1.27 for value in base),
    )
    return material


def surfaces(textured: bool) -> Mapping[str, Material]:
    stone = finish("Fine-grained slate paving", (0.13, 0.154, 0.155), 0.78)
    mat = finish("Slate-gray kneeling mat", (0.11, 0.13, 0.14), 0.78)
    if textured:
        grain(stone, (19, 17, 13), (0.100, 0.116, 0.117), (0.186, 0.191, 0.188))
        grain(mat, (66, 98, 16), (0.065, 0.083, 0.094), (0.158, 0.170, 0.177))

    return {
        "wood": board("Weathered warm cedar", 1.03),
        "pale_wood": board("Paler cedar board", 1.16),
        "dark_wood": board("Cedar reinforcement", 0.87),
        "wet": board("Water-darkened wood grain", 0.075, True),
        "stone": stone,
        "mat": mat,
        "rubber": finish("Charcoal molded foot", (0.025, 0.028, 0.027), 0.62),
        "brass": finish("Aged brass hanging eye", (0.53, 0.25, 0.042), 0.38, 0.31),
        "bronze": finish(
            "Patinated backing for brass hanging eye", (0.11, 0.052, 0.018), 0.55, 0.53
        ),
        "steel": finish("Brushed garden steel", (0.25, 0.28, 0.29), 0.31, 0.63),
        "copper": finish("Old copper screws", (0.31, 0.15, 0.057), 0.47, 0.33),
        "A": finish("Terracotta ceramic", (0.62, 0.19, 0.098), 0.43),
        "B": finish("Cobalt ceramic", (0.035, 0.15, 0.55), 0.39),
        "C": finish("Cream earthenware", (0.70, 0.58, 0.40), 0.40),
        "D": finish("Sage earthenware", (0.18, 0.37, 0.22), 0.43),
        "cloth": finish("Ochre canvas glove", (0.42, 0.25, 0.077), 0.79),
        "paper": finish("Recycled seed packet", (0.69, 0.65, 0.44), 0.73),
        "leaf_dark": finish("Dark greenhouse foliage", (0.045, 0.16, 0.02), 0.69),
        "leaf_light": finish("Fresh greenhouse foliage", (0.13, 0.28, 0.043), 0.66),
    }
