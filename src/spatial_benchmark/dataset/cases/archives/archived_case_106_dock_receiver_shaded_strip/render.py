"""Enable directional sun for the physical shadow fixture."""

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset


def build_scene(
    config: Record, _request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    import bpy
    from bpy.types import Scene
    from spatial_benchmark.dataset.authoring.service_scene_render import session

    base = session(config, preset)
    last_variant = None

    def prepare(capture: Capture) -> Scene:
        nonlocal last_variant
        scene = base.prepare_capture(capture)
        if capture.variant != last_variant:
            sun = bpy.data.lights.new("Overhead directional light", "SUN")
            sun.energy = 2.6
            sun.angle = 0.019
            sun_object = bpy.data.objects.new("Overhead directional light", sun)
            scene.collection.objects.link(sun_object)
            last_variant = capture.variant
        return scene

    return CaptureSession(prepare, base.inspect_capture, finish_pool=base.finish_pool)
