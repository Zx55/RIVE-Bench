"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_106_dock_receiver_shaded_strip.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="dock_receiver_shaded_strip",
    query="dock_receiver_shaded_strip",
    count=2,
    multiple=False,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
