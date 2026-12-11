"""Bind split level ball return verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_065_split_level_ball_return.layout import (
    CONTROLS,
    audit,
    decode,
)

RECIPE = scene_recipe(
    prefix="split_level_ball_return",
    query="split_level_ball_return",
    count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
