"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_181_crossed_runner_floor_contacts.layout import (
    CONTROLS,
    audit,
    decode,
)

RECIPE = scene_recipe(
    prefix="crossed_runner_floor_contacts",
    query="crossed_runner_floor_contacts",
    count=3,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
