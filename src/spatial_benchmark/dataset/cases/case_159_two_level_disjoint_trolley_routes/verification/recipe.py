"""Read this case's calibrated source marks and bind the checked scene."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.case_159_two_level_disjoint_trolley_routes.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=6,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)
