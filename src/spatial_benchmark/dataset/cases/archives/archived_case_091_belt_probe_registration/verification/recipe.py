"""Binds original RGB meter readings to exact case verdicts."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_091_belt_probe_registration.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=2,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=False,
    controls=CONTROLS,
)
