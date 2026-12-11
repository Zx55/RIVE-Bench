"""Thin transparent tank walls share the measured interior of the rendered vessel."""

import bpy

from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.service_scene_render import session as ordinary
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset


def glass() -> bpy.types.Material:
    mat = bpy.data.materials.new("Thin clear acrylic tank wall")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    transmission = nodes.new("ShaderNodeBsdfTransparent")
    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs["Color"].default_value = (0.54, 0.68, 0.62, 1.0)
    mixture = nodes.new("ShaderNodeMixShader")
    mixture.inputs[0].default_value = 0.13
    out = nodes.new("ShaderNodeOutputMaterial")
    for source, target in (
        (transmission.outputs[0], mixture.inputs[1]),
        (diffuse.outputs[0], mixture.inputs[2]),
        (mixture.outputs[0], out.inputs["Surface"]),
    ):
        mat.node_tree.links.new(source, target)
    return mat


def session(layout: Record, preset: RenderPreset) -> CaptureSession:
    base = ordinary(layout, preset)

    def prep(capture: Capture) -> bpy.types.Scene:
        scene = base.prepare_capture(capture)
        if "Evaluated tank wall 0" not in scene.objects:
            mat = glass()
            sheets = (
                p
                for p in layout["worlds"][capture.variant]["solids"]
                if p["kind"] == "glass"
            )
            for i, p in enumerate(sheets):
                cube(f"Evaluated tank wall {i}", p["point"], p["size"], mat, 0)
        return scene

    return CaptureSession(prep, base.inspect_capture, finish_pool=base.finish_pool)
