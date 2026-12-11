"""Bind the registered RGB dimensions and drive topology to exact option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.case_123_keyed_rotary_carrier.layout import (
    CASE_ID,
    CONTROLS,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=4,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)
