"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_104_closed_lift_frame_linkage.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="closed_lift_frame_linkage",
    query="closed_lift_frame_linkage",
    count=2,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
