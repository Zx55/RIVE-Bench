"""Light the porch diffusely so the upward view alone carries canopy position."""

from dataclasses import replace

from bpy.types import Scene

from spatial_benchmark.dataset.authoring.service_scene_render import session as standard
from spatial_benchmark.dataset.authoring.spec import Capture, CaptureSession, Record
from spatial_benchmark.dataset.case import RenderPreset

from .layout import UPPER_FIXTURE_PREFIX


def session(config: Record, preset: RenderPreset) -> CaptureSession:
    base = standard(config, preset)

    def prepare(capture: Capture) -> Scene:
        scene = base.prepare_capture(capture)
        for item in scene.objects:
            if item.name.split(".")[0] in {"lock", "rooflower", "roofupper"} or (
                item.name.startswith(UPPER_FIXTURE_PREFIX)
            ):
                item.visible_shadow = False
                item.visible_diffuse = False
                item.visible_glossy = False
        return scene

    return replace(base, prepare_capture=prepare)
