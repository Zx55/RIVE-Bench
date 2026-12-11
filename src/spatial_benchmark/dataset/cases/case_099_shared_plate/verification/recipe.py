"""Read the finite kart dimensions and indexed delays from originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.case_099_shared_plate.layout import CONTROLS, QUERY

RECIPE = create_recipe(
    prefix="shared_plate",
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)
