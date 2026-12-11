"""Bind archive case turn bays verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_116_archive_case_turn_bays.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="archive_case_turn_bays",
    query="archive_case_turn_bays",
    count=5,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
