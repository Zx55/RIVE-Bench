"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_122_river_gravel_bar_high_water.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="river_gravel_bar_high_water",
    query="river_gravel_bar_high_water",
    count=3,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
