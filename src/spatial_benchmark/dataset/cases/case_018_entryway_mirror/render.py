"""Render natural camera views, paired controls and a private view from the mat."""

import argparse
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.render import save_blend
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import (
    dressing,
    view_geometry,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import case as spec
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import layout as w
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.scene import (
    architecture,
    furnishings,
    lighting,
    materials,
    umbrella,
)


def target_hit(
    scene: bpy.types.Scene, eye: Vector, target: Vector, root: bpy.types.Object
) -> bool:
    result = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), eye, (target - eye).normalized()
    )
    return bool(result[0] and result[4].parent == root)


def camera_probe(
    scene: bpy.types.Scene,
    camera: bpy.types.Object,
    points: tuple[Vector, ...],
    target: bpy.types.Object,
    mirror: bpy.types.Object,
) -> dict[str, bool]:
    eye = camera.location
    depsgraph = bpy.context.evaluated_depsgraph_get()
    direct = reflected = False
    for point in points:
        view = world_to_camera_view(scene, camera, point)
        if view.z > 0 and 0 < view.x < 1 and 0 < view.y < 1:
            direct |= target_hit(scene, eye, point, target)

        virtual = Vector((2 * mirror.location.x - point.x, point.y, point.z))
        view = world_to_camera_view(scene, camera, virtual)
        if not (view.z > 0 and 0 < view.x < 1 and 0 < view.y < 1):
            continue
        hit = scene.ray_cast(depsgraph, eye, (virtual - eye).normalized())
        if hit[0] and hit[4] == mirror:
            direction = (point - hit[1]).normalized()
            reflected |= target_hit(scene, hit[1] + 0.001 * direction, point, target)
    return {"direct": direct, "mirror": reflected}


def open_scene(request: RenderRequest, preset: RenderPreset) -> CaptureSession:
    assets = request.assets
    if assets is None:
        raise ValueError("The entryway render requires --assets.")

    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    m = materials(assets)
    envelope = architecture(m)
    mirror = furnishings(m, assets)
    if preset.background_clutter:
        dressing.add_dressing()
    if request.extra_clutter:
        dressing.add_extra_clutter(m)
    toy = umbrella(m)
    lighting(scene)

    views = spec.CASE.views(request.stage)
    mirror_view = views[0]
    camera_geometry = {}
    mat_visibility = {}

    def prepare_capture(capture: Capture) -> bpy.types.Scene:
        toy.location = (w.POSITIONS[capture.variant], w.UMBRELLA_Y, w.UMBRELLA_Z)
        return scene

    def inspect_capture(
        scene: bpy.types.Scene, camera: bpy.types.Object, capture: Capture
    ) -> Record:
        points = tuple(
            child.matrix_world @ (vertex.co * 0.985)
            for child in toy.children
            if child.type == "MESH"
            for vertex in child.data.vertices
        ) + tuple(
            toy.location + Vector((0, 0, z)) for z in (-0.26, -0.13, -0.03, 0.05, 0.15)
        )
        if capture.private:
            mat_visibility[capture.variant] = any(
                target_hit(scene, camera.location, point, toy) for point in points
            )
            return {"direct": mat_visibility[capture.variant]}

        reflected = capture.view.id == mirror_view.id
        observed = camera_probe(scene, camera, points, toy, mirror)
        if observed != {"direct": False, "mirror": reflected}:
            raise ValueError(
                f"Unexpected visibility in {capture.variant}/{capture.view.name}: {observed}"
            )
        if (
            reflected
            and not camera_probe(scene, camera, (toy.location.copy(),), toy, mirror)[
                "mirror"
            ]
        ):
            raise ValueError(
                f"The exact mirror witness does not reach the {capture.variant} umbrella."
            )
        if capture.view.id == views[-1].id:
            cameras = {view.name: scene.objects[view.name] for view in views}
            camera_geometry[capture.variant] = view_geometry.export(
                scene, cameras, toy, mirror, points
            )
        return observed

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        visibility = {variant: {} for variant in w.POSITIONS}
        for item in captures:
            capture = item.capture
            if not capture.private:
                visibility[capture.variant][capture.view.name] = item.findings

        toy.location = (w.POSITIONS["base"], w.UMBRELLA_Y, w.UMBRELLA_Z)
        for part in envelope:
            part.hide_render = True
        preview = g.perspective((7.6, -7.3, 8.0), (-0.10, 0.65, 0.67), 32)
        preview.name = "Private cutaway"
        g.render(scene, preview, output / "room-preview.png")
        for part in envelope:
            part.hide_render = False
        scene.camera = scene.objects["02-shoe-bench"]
        save_blend(output / "room.blend")

        return {
            "mat_visibility": mat_visibility,
            "source_visibility": visibility,
            "camera_geometry": camera_geometry,
            "mirror_x": mirror.location.x,
            "dressed": preset.background_clutter,
        }

    return CaptureSession(prepare_capture, inspect_capture, finish_pool=finish_pool)


def main() -> None:
    from spatial_benchmark.dataset.authoring.pipeline import render_stage

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()
    render_stage(
        spec.CASE,
        RenderRequest(
            root=args.output.resolve(),
            stage="dressed" if args.dressed else "realistic",
            assets=args.assets.resolve(),
            samples=args.samples,
        ),
    )


if __name__ == "__main__":
    main()
