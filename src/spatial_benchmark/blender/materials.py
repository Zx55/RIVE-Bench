"""Procedural materials shared by 3D scenes."""

import bpy

from spatial_benchmark.blender import geometry as g


def wood_material() -> bpy.types.Material:
    wood = g.material("Oak", (0.39, 0.22, 0.10), shader="diffuse")
    tree = wood.node_tree
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3.4
    tex.inputs["Detail"].default_value = 2.1
    coords = tree.nodes.new("ShaderNodeTexCoord")
    scale = tree.nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (2.8, 65.0, 28.0)
    tree.links.new(coords.outputs["Object"], scale.inputs[0])
    tree.links.new(scale.outputs[0], tex.inputs["Vector"])
    tones = tree.nodes.new("ShaderNodeValToRGB")
    tones.color_ramp.elements[0].position = 0.23
    tones.color_ramp.elements[0].color = (0.21, 0.102, 0.032, 1)
    tones.color_ramp.elements[1].position = 0.78
    tones.color_ramp.elements[1].color = (0.55, 0.34, 0.17, 1)
    tree.links.new(tex.outputs["Fac"], tones.inputs[0])
    tree.links.new(tones.outputs[0], tree.nodes.get("Diffuse BSDF").inputs["Color"])
    return wood
