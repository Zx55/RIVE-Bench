"""Bind mesh screen reading seat verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_010_mesh_screen_reading_seat.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="mesh_screen_reading_seat",
    query="mesh_screen_reading_seat",
    count=5,
    multiple=False,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
