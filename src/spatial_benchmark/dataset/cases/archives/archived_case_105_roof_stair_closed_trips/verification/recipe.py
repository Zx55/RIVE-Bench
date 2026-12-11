"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_105_roof_stair_closed_trips.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="roof_stair_closed_trips",
    query="roof_stair_closed_trips",
    count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
