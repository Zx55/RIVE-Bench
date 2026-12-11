"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_180_spillboard_return_overpass.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="spillboard_return_overpass",
    query="spillboard_return_overpass",
    count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
