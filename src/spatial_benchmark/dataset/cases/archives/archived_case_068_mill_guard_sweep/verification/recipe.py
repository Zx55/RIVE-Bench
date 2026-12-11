"""Bind mill guard sweep verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_068_mill_guard_sweep.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="mill_guard_sweep",
    query="mill_guard_sweep",
    count=2,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
