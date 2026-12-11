"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_118_split_rain_garden_test.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="split_rain_garden_test",
    query="split_rain_garden_test",
    count=2,
    multiple=False,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
