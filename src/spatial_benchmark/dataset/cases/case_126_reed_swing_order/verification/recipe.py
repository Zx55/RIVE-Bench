"""Independent RGB reads and per-option source predicates."""

from pathlib import Path
from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from ..layout import CASE_ID, CONTROLS, QUERY, read_indices

RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=3,
    lean=Path(__file__).resolve().parents[1] / "lean",
    multiple=True,
    controls=CONTROLS,
    categorical=read_indices,
)
