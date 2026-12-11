"""RGB measurement and Lean proof registration for this case."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe

from ..layout import CASE_ID, CONTROLS

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    read_count=4,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=False,
    controls=CONTROLS,
)
