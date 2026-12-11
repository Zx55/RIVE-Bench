"""Bind removable pond walkway verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_121_removable_pond_walkway.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="removable_pond_walkway",
    query="removable_pond_walkway",
    count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
