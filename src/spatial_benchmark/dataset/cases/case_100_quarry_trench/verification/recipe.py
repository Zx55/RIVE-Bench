"""Read the wet-volume planes and tank dimensions from originals."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
)

from spatial_benchmark.dataset.cases.case_100_quarry_trench.layout import (
    CONTROLS,
    QUERY,
)

RECIPE = create_recipe(
    prefix="quarry_trench",
    query=QUERY,
    read_count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
)
