"""Evidence extraction, Lean instances, and photographed-source checks."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from ..layout import CASE_ID, CONTROLS, QUERY

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
)
