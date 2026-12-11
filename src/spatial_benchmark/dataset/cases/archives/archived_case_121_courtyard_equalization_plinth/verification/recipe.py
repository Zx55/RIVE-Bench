"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_121_courtyard_equalization_plinth.layout import (
    CONTROLS,
    audit,
    decode,
)

RECIPE = scene_recipe(
    prefix="courtyard_equalization_plinth",
    query="courtyard_equalization_plinth",
    count=3,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
