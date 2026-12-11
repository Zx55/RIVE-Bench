"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_198_atrium_cord_stud_clearance.layout import (
    CONTROLS,
    audit,
    decode,
)

RECIPE = scene_recipe(
    prefix="atrium_cord_stud_clearance",
    query="atrium_cord_stud_clearance",
    count=3,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
