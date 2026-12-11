"""Source measurements and Lean query binding for the checked optical setup."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_012_return_through_perforated_screen.layout import (
    CASE_ID,
    CONTROLS,
    QUERY,
)

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=4,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)
