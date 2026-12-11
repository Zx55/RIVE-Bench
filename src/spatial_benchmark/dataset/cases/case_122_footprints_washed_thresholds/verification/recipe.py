"""Bind footprints across washed thresholds verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_122_footprints_washed_thresholds.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="footprints_washed_thresholds",
    query="footprints_washed_thresholds",
    count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
