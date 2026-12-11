"""Extract witnessed grid cells from the original Blender exposures."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.case_115_drawer_front_catch.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)
