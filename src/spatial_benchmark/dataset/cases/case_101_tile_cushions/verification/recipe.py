"""Read the cushion order and first-return openings from originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.case_101_tile_cushions.layout import (
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix="tile_cushions",
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)
