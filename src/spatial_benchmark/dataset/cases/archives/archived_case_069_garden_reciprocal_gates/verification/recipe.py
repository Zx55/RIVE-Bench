"""Bind garden reciprocal gates verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_069_garden_reciprocal_gates.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="garden_reciprocal_gates",
    query="garden_reciprocal_gates",
    count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
