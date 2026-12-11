"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_119_park_step_free_lanes.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="park_step_free_lanes",
    query="park_step_free_lanes",
    count=2,
    multiple=False,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
