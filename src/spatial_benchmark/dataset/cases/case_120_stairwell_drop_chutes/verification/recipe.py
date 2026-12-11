"""Bind stairwell drop chutes verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_120_stairwell_drop_chutes.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="stairwell_drop_chutes",
    query="stairwell_drop_chutes",
    count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
