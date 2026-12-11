"""Form actual holes in the mounted plates before any source shot."""

from dataclasses import replace
from math import hypot, pi

import bpy
from bpy.types import Object, Scene

from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.service_scene_render import session as standard
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import HEAD, HOLE, NECK, PLATE_Y, SHANK, TAIL


def cut(plate: Object, tool: Object) -> None:
    slot = plate.modifiers.new("Through cut", "BOOLEAN")
    slot.operation = "DIFFERENCE"
    slot.solver = "EXACT"
    slot.object = tool
    bpy.context.view_layer.objects.active = plate
    bpy.ops.object.modifier_apply(modifier=slot.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def make_opening(scene: Scene, row: Record) -> Record:
    x, z = row["screw_x"], row["center_z"]
    shift = row["offset_mm"] / 1000
    circle = x - shift
    tail = x + (TAIL if shift > 0 else -TAIL) / 1000
    plate = scene.objects[row["part"]]
    channel = cube(
        "Temporary linear throat cutter",
        ((circle + tail) / 2, PLATE_Y, z),
        (abs(tail - circle), 0.063, 2 * NECK / 1000),
        plate.data.materials[0],
        0,
    )
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=128,
        radius=HOLE / 1000,
        depth=0.058,
        location=(circle, PLATE_Y, z),
        rotation=(pi / 2, 0, 0),
    )
    opening = bpy.context.object
    cut(plate, channel)
    cut(plate, opening)
    verts = [plate.matrix_world @ v.co for v in plate.data.vertices]
    rim = [p for p in verts if abs(1000 * hypot(p[0] - circle, p[2] - z) - HOLE) < 0.06]
    lip = [
        p
        for p in verts
        if abs(1000 * (p[0] - tail)) < 0.015
        and abs(1000 * abs(p[2] - z) - NECK) < 0.015
    ]
    label = "".join(word[0] for word in row["part"].split()[-2:])
    head = scene.objects[f"Retaining head {label}"]
    stem = scene.objects[f"Anchored screw stem {label}"]
    head_bound = [head.matrix_world @ vertex.co for vertex in head.data.vertices]
    stem_bound = [stem.matrix_world @ vertex.co for vertex in stem.data.vertices]
    head_y_hi = max(v[1] for v in head_bound)
    plate_y_lo = min(v[1] for v in verts)
    stem_y_hi = max(v[1] for v in stem_bound)
    return {
        "circular_vertices": len(rim),
        "tail_vertices": len(lip),
        "head_axial_clearance_um": round(1e6 * (plate_y_lo - head_y_hi)),
        "stem_enters_wall_um": round(1e6 * stem_y_hi),
        "head_radius_mm": round(500 * head.dimensions.x, 3),
        "stem_radius_mm": round(500 * stem.dimensions.x, 3),
    }


def session(config: Record, preset: RenderPreset) -> CaptureSession:
    base = standard(config, preset)
    outcomes = {}

    def prepare(capture: Capture) -> Scene:
        scene = base.prepare_capture(capture)
        variant = capture.variant
        if variant not in outcomes:
            rows = config["worlds"][variant]["openings"]
            outcomes[variant] = {row["part"]: make_opening(scene, row) for row in rows}
            for result in outcomes[variant].values():
                if (
                    result["circular_vertices"] < 170
                    or result["tail_vertices"] < 4
                    or result["head_axial_clearance_um"] <= 0
                    or result["stem_enters_wall_um"] <= 0
                    or result["head_radius_mm"] != HEAD
                    or result["stem_radius_mm"] != SHANK
                ):
                    raise ValueError(
                        f"The evaluated real through plate disagrees with its geometry: {result}"
                    )
        return scene

    def finish(root, captures: list[RenderedCapture]) -> Record:
        assert base.finish_pool is not None
        return base.finish_pool(root, captures) | {"evaluated_plates": outcomes}

    return replace(base, prepare_capture=prepare, finish_pool=finish)
