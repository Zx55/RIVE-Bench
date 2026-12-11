"""Bind checked scene instances to the independent option predicates."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_101_yard_inspection_ports.layout import (
    CASE_ID,
    CONTROLS,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)
