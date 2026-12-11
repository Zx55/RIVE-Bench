"""Bind three way rail distributor verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_119_three_way_rail_distributor.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="three_way_rail_distributor",
    query="three_way_rail_distributor",
    count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
