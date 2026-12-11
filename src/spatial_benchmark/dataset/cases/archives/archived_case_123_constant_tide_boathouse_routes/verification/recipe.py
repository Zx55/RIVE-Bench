"""Verify the selected originals and individual option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_123_constant_tide_boathouse_routes.layout import (
    CONTROLS,
    audit,
    decode,
)

RECIPE = scene_recipe(
    prefix="constant_tide_boathouse_routes",
    query="constant_tide_boathouse_routes",
    count=4,
    multiple=True,
    lean=Path(__file__).parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
